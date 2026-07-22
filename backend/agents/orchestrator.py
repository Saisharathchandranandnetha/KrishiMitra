"""
KrishiMitra Orchestrator Agent (Enterprise LangGraph Edition)
Central coordinator that routes queries to specialist agents using a
Stateful Graph (LangGraph), allowing for loops, debate, and self-correction.
"""
import time
import asyncio
from typing import Optional, Dict, Any, Tuple, TypedDict, List
from datetime import datetime
from langgraph.graph import StateGraph, START, END

from models.schemas import (
    QueryInput, ProcessedQuery, Advisory, AuditTrail,
    AgentDecision, AgentName, QueryType, ComplianceStatus
)
from agents.input_processor import input_processor
from agents.crop_diagnostician import crop_diagnostician
from agents.weather_analyzer import weather_analyzer
from agents.market_intelligence import market_intelligence
from agents.scheme_advisor import scheme_advisor
from agents.soil_analyzer import soil_analyzer
from agents.compliance_guardian import compliance_guardian
from agents.advisory_generator import advisory_generator
from agents.audit_logger import audit_logger
from agents.research_agent import research_agent
from agents.location_intelligence import location_intelligence
from tools.yield_predictor import yield_predictor
from providers.router import llm_router


# ==========================================
# 1. Define the Graph State
# ==========================================
class GraphState(TypedDict, total=False):
    query_input: QueryInput
    user_organic: bool
    days_to_harvest: Optional[int]
    start_time: float
    trail: AuditTrail
    
    # Data payloads
    processed: Optional[ProcessedQuery]
    results: Dict[str, Tuple[Any, Optional[AgentDecision]]]
    compliance_res: Optional[Any]
    geo_res: Optional[Any]
    
    # Advisory & Debate
    draft_advisory: Optional[Advisory]
    critic_feedback: Optional[str]
    revision_count: int
    final_advisory: Optional[Advisory]


class OrchestratorAgent:
    """
    Enterprise Orchestrator using LangGraph.
    Implements a Supervisor-Critic model where the final advisory
    is reviewed by a Critic Agent. If flawed, it is looped back to Synthesis.
    """
    def __init__(self):
        # Build the LangGraph
        self.workflow = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(GraphState)
        
        # Add Nodes
        workflow.add_node("gather_data", self._node_gather_data)
        workflow.add_node("synthesize", self._node_synthesize)
        workflow.add_node("critic", self._node_critic)
        
        # Define the flow
        workflow.add_edge(START, "gather_data")
        workflow.add_edge("gather_data", "synthesize")
        workflow.add_edge("synthesize", "critic")
        
        # Conditional Edge (Debate Loop)
        workflow.add_conditional_edges(
            "critic",
            self._route_critic,
            {
                "approve": END,
                "reject": "synthesize"
            }
        )
        
        return workflow.compile()

    # ==========================================
    # 2. Graph Nodes
    # ==========================================
    async def _node_gather_data(self, state: GraphState) -> Dict:
        """Node 1: Process input and run all required tools in parallel."""
        query_input = state["query_input"]
        trail = state["trail"]
        
        # Quick greeting check (bypass graph if standard greeting)
        from agents.input_processor import detect_greeting
        if detect_greeting(query_input.text or ""):
            # Handled synchronously in process_query before graph execution
            pass

        # Input Processing
        processed, in_dec = await input_processor.process(query_input)
        audit_logger.record_decision(trail.trace_id, in_dec)

        # Determine Agents
        agents_to_run = self._determine_agents(processed)
        
        # 🧭 1. Geographic Intelligence (Executed First)
        geo_res, geo_decision = await location_intelligence.analyze(processed)
        audit_logger.record_decision(trail.trace_id, geo_decision)
        
        # Parallel Execution
        results = await self._execute_agents_parallel(
            processed, agents_to_run, state["user_organic"], state["days_to_harvest"]
        )

        for name, (res, dec) in results.items():
            if dec: audit_logger.record_decision(trail.trace_id, dec)

        # Compliance Check
        diagnosis = results.get("diagnosis", (None, None))[0]
        comp_res, comp_dec = await compliance_guardian.validate(
            diagnosis=diagnosis,
            advisory_text=processed.normalized_text,
            is_organic=state["user_organic"],
            crop=processed.crop_mentioned or "",
            days_to_harvest=state["days_to_harvest"],
        )
        audit_logger.record_decision(trail.trace_id, comp_dec)

        return {"processed": processed, "results": results, "compliance_res": comp_res, "geo_res": geo_res}

    async def _node_synthesize(self, state: GraphState) -> Dict:
        """Node 2: Generate the advisory draft, factoring in any critic feedback."""
        processed = state["processed"]
        results = state["results"]
        comp_res = state["compliance_res"]
        geo_res = state.get("geo_res")
        
        diagnosis = results.get("diagnosis", (None, None))[0]
        weather_res = results.get("weather", (None, None))[0]
        market_res = results.get("market", (None, None))[0]
        scheme_res = results.get("schemes", (None, None))[0]
        soil_res = results.get("soil", (None, None))[0]
        research_docs = results.get("research", ([], None))[0]

        # 🧠 Deterministic Math Model Execution
        yield_pred = None
        if processed.crop_mentioned and weather_res and soil_res and soil_res.data:
            # Extract parameters for the Machine Learning model
            total_rain = sum((wd.rainfall_mm or 0) for wd in weather_res.forecast_7day)
            avg_temp = 28.0 # fallback
            temps = [wd.temperature_max for wd in weather_res.forecast_7day if wd.temperature_max]
            if temps: avg_temp = sum(temps)/len(temps)
            
            soil_ph = soil_res.data.ph_water or 7.0
            
            # Predict yield!
            yield_pred = yield_predictor.predict_yield(
                crop_name=processed.crop_mentioned,
                rainfall_mm=total_rain * 4, # Scale 7-day rain to monthly rough estimate
                temp_c=avg_temp,
                soil_ph=soil_ph,
                fertilizer_kg=120.0
            )

        # Log if we are entering a Self-Correction loop
        if state.get("critic_feedback") and state["critic_feedback"] != "approved":
            print(f"🔄 LangGraph Loop Triggered: Regenerating Advisory based on Critic Feedback:\n {state['critic_feedback']}")

        advisory, gen_decision = await advisory_generator.generate(
            query=processed,
            diagnosis=diagnosis,
            weather=weather_res,
            market=market_res,
            schemes=scheme_res,
            soil=soil_res,
            yield_prediction=yield_pred,
            research_docs=research_docs,
            compliance=comp_res,
            geo_data=geo_res,
        )
        audit_logger.record_decision(state["trail"].trace_id, gen_decision)
        
        rev_count = state.get("revision_count", 0) + 1
        return {"draft_advisory": advisory, "revision_count": rev_count}

    async def _node_critic(self, state: GraphState) -> Dict:
        """Node 3: Review the draft. Return PASS or FAIL."""
        draft = state["draft_advisory"]
        rev_count = state.get("revision_count", 1)
        
        # Limit loops to prevent infinite LLM generation
        if rev_count >= 2:
            return {"final_advisory": draft, "critic_feedback": "approved"}
            
        print("🕵️ LangGraph Critic Phase: Evaluating Draft Advisory for Context Collisions...")
        
        # Fast LLM Evaluation
        critic_prompt = f"""
        Query Intent: {state["processed"].query_type.value}
        Draft Solution: {draft.summary}
        
        Rule: If the Intent is SEED_RECOMMENDATION or CROP_CALENDAR, the Draft MUST NOT explicitly tell the farmer to "sell their harvest now" (since they haven't grown it yet). It should only discuss selling as a FUTURE strategy.
        Output exactly 'APPROVE' if it follows the rule. Output 'REJECT: [Reason]' if it violates the rule.
        """
        eval_result = await llm_router.complete(
            [{"role": "user", "content": critic_prompt}],
            system_prompt="You are a strict QA critic.",
            max_tokens=20
        )
        
        result_text = eval_result["content"].strip().upper()
        if "REJECT" in result_text:
            return {"critic_feedback": result_text}
            
        return {"final_advisory": draft, "critic_feedback": "approved"}

    def _route_critic(self, state: GraphState) -> str:
        """Conditional Router: Where to go after the Critic? """
        if state.get("critic_feedback") == "approved":
            return "approve"
        return "reject"

    # ==========================================
    # 3. Execution & Helpers
    # ==========================================
    async def process_query(
        self,
        query_input: QueryInput,
        user_organic: bool = False,
        days_to_harvest: Optional[int] = None,
    ) -> Tuple[Advisory, AuditTrail]:
        """Main entry point for API consumption."""
        total_start = time.time()
        
        trail = audit_logger.create_trail(
            query_id=query_input.id,
            user_id=query_input.user_id,
            query_summary=query_input.text or "Voice/Image query",
        )

        # Handle simple greetings instantly (Bypass Graph for extreme speed)
        from agents.input_processor import detect_greeting
        if detect_greeting(query_input.text or ""):
            advisory = Advisory(
                query_id=query_input.id,
                summary="Hello! I'm KrishiMitra, your AI agricultural advisor. What can I help you grow today?",
                agents_used=[AgentName.INPUT_PROCESSOR.value],
                trace_id=trail.trace_id,
                generation_time_ms=int((time.time() - total_start) * 1000),
            )
            audit_logger.complete_trail(trail.trace_id)
            return advisory, trail

        # Initialize Graph State
        initial_state = {
            "query_input": query_input,
            "user_organic": user_organic,
            "days_to_harvest": days_to_harvest,
            "start_time": total_start,
            "trail": trail,
            "revision_count": 0,
            "critic_feedback": None
        }

        # ✨ Execute LangGraph Stateful Workflow ✨
        final_state = await self.workflow.ainvoke(initial_state)

        # Finalize
        advisory = final_state["final_advisory"]
        advisory.trace_id = trail.trace_id
        advisory.generation_time_ms = (time.time() - total_start) * 1000
        
        comp_res = final_state.get("compliance_res")
        audit_logger.complete_trail(
            trail.trace_id,
            compliance_status=comp_res.status if comp_res else ComplianceStatus.APPROVED,
        )

        return advisory, trail

    def _determine_agents(self, query: ProcessedQuery) -> list:
        query_agent_map = {
            QueryType.CROP_DIAGNOSIS: ["diagnosis", "weather", "market", "schemes", "soil", "research"],
            QueryType.MARKET_PRICE: ["market", "research"],
            QueryType.SELL_TIMING: ["market", "weather"],
            QueryType.SCHEME_QUERY: ["schemes", "research"],
            QueryType.SEED_RECOMMENDATION: ["weather", "market", "schemes", "soil", "research"],
            QueryType.GENERAL_ADVISORY: ["weather", "market", "schemes", "soil", "research"],
            QueryType.FERTILIZER_ADVICE: ["weather", "soil", "research"],
            QueryType.SOIL_ANALYSIS: ["weather", "soil"]
        }
        agents = query_agent_map.get(query.query_type, ["weather", "market", "soil", "research"])

        if query.requires_weather and "weather" not in agents: agents.append("weather")
        if query.requires_market and "market" not in agents: agents.append("market")
        if query.requires_scheme and "schemes" not in agents: agents.append("schemes")
        # Trigger diagnosis when intent clearly indicates pest/disease, or direct evidence exists.
        diagnosis_intents = {QueryType.CROP_DIAGNOSIS, QueryType.PEST_IDENTIFICATION}
        if (
            query.query_type in diagnosis_intents
            or query.has_image
            or bool(query.pest_mentioned)
        ) and "diagnosis" not in agents:
            agents.insert(0, "diagnosis")
        return agents

    async def _execute_agents_parallel(
        self, query, agents_to_run, user_organic, days_to_harvest
    ) -> Dict:
        results = {}
        parallel_tasks = {}

        if "diagnosis" in agents_to_run: parallel_tasks["diagnosis"] = crop_diagnostician.diagnose(query, user_organic, days_to_harvest)
        if "weather" in agents_to_run: parallel_tasks["weather"] = weather_analyzer.analyze(query)
        if "market" in agents_to_run: parallel_tasks["market"] = market_intelligence.analyze(query)
        if "schemes" in agents_to_run: parallel_tasks["schemes"] = scheme_advisor.analyze(query)
        if "soil" in agents_to_run: parallel_tasks["soil"] = soil_analyzer.analyze(query)
        if "research" in agents_to_run: parallel_tasks["research"] = research_agent.analyze(query)

        if parallel_tasks:
            names = list(parallel_tasks.keys())
            coros = list(parallel_tasks.values())
            try:
                completed = await asyncio.gather(*coros, return_exceptions=True)
                for name, res in zip(names, completed):
                    if isinstance(res, Exception):
                        results[name] = (None, AgentDecision(agent_name=AgentName.ORCHESTRATOR, error=str(res)))
                    else:
                        results[name] = res
            except Exception as e:
                for name, coro in zip(names, coros):
                    try:
                        results[name] = await coro
                    except Exception as inner_e:
                        results[name] = (None, AgentDecision(agent_name=AgentName.ORCHESTRATOR, error=str(inner_e)))

        return results

    async def get_health(self) -> Dict[str, Any]:
        from providers.router import llm_router
        return {
            "status": "healthy_langgraph_enterprise",
            "timestamp": datetime.utcnow().isoformat(),
            "providers": llm_router.get_provider_health(),
            "agent_metrics": audit_logger.get_agent_metrics(),
            "total_queries_processed": len(audit_logger.trails),
        }

# Singleton
orchestrator = OrchestratorAgent()
