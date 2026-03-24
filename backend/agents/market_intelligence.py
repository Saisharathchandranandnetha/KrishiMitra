"""
KrishiMitra Market Intelligence Agent
Provides market analysis, sell/hold recommendations, and profitability calculations.
"""
import time
from typing import Tuple, Optional
from models.schemas import (
    MarketAnalysis, ProcessedQuery, AgentDecision, AgentName, Location
)
from tools.market import market_tool


class MarketIntelligenceAgent:
    """Analyzes market data and provides actionable sell/hold recommendations."""

    async def analyze(
        self,
        query: ProcessedQuery,
        quantity_quintals: float = 10,
        storage_days: int = 30,
    ) -> Tuple[MarketAnalysis, AgentDecision]:
        """Get complete market analysis for farmer's crop."""
        start_time = time.time()
        decision = AgentDecision(agent_name=AgentName.MARKET_INTELLIGENCE)

        try:
            commodity = query.crop_mentioned or "cotton"
            location = query.location or Location(
                district="Warangal", state="Telangana",
                latitude=17.97, longitude=79.58
            )

            analysis = await market_tool.get_market_analysis(
                commodity=commodity,
                location=location,
                quantity_quintals=quantity_quintals,
                storage_days_available=storage_days,
            )

            decision.tool_calls.append({
                "tool": "agmarknet_api",
                "commodity": commodity,
                "location": f"{location.district}, {location.state}",
                "mandis_checked": len(analysis.current_prices),
            })

            decision.confidence = 0.8
            decision.latency_ms = (time.time() - start_time) * 1000
            decision.output_summary = (
                f"Market: {commodity} at {len(analysis.current_prices)} mandis. "
                f"Best: {analysis.best_mandi.mandi_name if analysis.best_mandi else 'N/A'} "
                f"at INR {analysis.best_mandi.modal_price if analysis.best_mandi else 0}/q. "
                f"Recommendation: {analysis.sell_recommendation}"
            )

            return analysis, decision

        except Exception as e:
            decision.error = str(e)
            decision.latency_ms = (time.time() - start_time) * 1000
            return MarketAnalysis(
                commodity=query.crop_mentioned or "unknown",
                sources=["Market data temporarily unavailable"],
            ), decision


# Singleton
market_intelligence = MarketIntelligenceAgent()
