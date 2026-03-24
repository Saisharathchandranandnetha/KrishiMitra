import time
import asyncio
from typing import Tuple, List, Dict
from models.schemas import ProcessedQuery, AgentDecision, AgentName
from db.document_rag import document_rag

class ResearchAgent:
    """Interacts with the local Document RAG (ChromaDB) to fetch scientific knowledge."""
    async def analyze(self, query: ProcessedQuery) -> Tuple[List[Dict], AgentDecision]:
        start = time.time()
        
        decision = AgentDecision(agent_name=AgentName.RESEARCH_AGENT) 
        
        try:
            # ChromaDB is synchronous, so we offload it to a thread
            docs = await asyncio.to_thread(document_rag.search_documents, query.normalized_text, 2)
            
            if len(docs) > 0:
                decision.confidence = 0.95 
                decision.output_summary = f"Queried ICAR Vector DB. Found scientific match: {docs[0]['source']}."
            else:
                decision.confidence = 0.0
                decision.output_summary = "No matching scientific literature found in RAG DB."
            
            decision.latency_ms = (time.time() - start) * 1000
            
            return docs, decision
        except Exception as e:
            decision.error = str(e)
            return [], decision

research_agent = ResearchAgent()
