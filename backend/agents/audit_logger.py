"""
KrishiMitra Audit Logger Agent
Records every agent decision for full traceability and compliance.
"""
import time
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from models.schemas import (
    AuditTrail, AgentDecision, AgentName, ComplianceStatus
)


class AuditLoggerAgent:
    """
    Records complete audit trails for every query.
    In production, writes to Supabase. For now, in-memory with console backup.
    """

    def __init__(self):
        self.trails: Dict[str, AuditTrail] = {}  # In-memory store
        self._buffer: List[AuditTrail] = []  # Buffer for failed writes

    def create_trail(self, query_id: str, user_id: Optional[str] = None, query_summary: str = "") -> AuditTrail:
        """Create a new audit trail for a query."""
        trail = AuditTrail(
            query_id=query_id,
            user_id=user_id,
            query_summary=query_summary[:500],
            started_at=datetime.utcnow(),
        )
        self.trails[trail.trace_id] = trail
        return trail

    def record_decision(self, trace_id: str, decision: AgentDecision):
        """Record an agent's decision in the audit trail."""
        trail = self.trails.get(trace_id)
        if not trail:
            return

        decision.timestamp = datetime.utcnow()
        trail.decisions.append(decision)
        trail.total_tokens_used += decision.tokens_used
        trail.total_latency_ms += decision.latency_ms

        if decision.provider_used and decision.provider_used not in trail.providers_used:
            trail.providers_used.append(decision.provider_used)

        if decision.error:
            trail.errors_encountered += 1

        if decision.fallback_used:
            trail.fallbacks_used += 1

    def complete_trail(self, trace_id: str, compliance_status: ComplianceStatus = ComplianceStatus.APPROVED):
        """Mark trail as complete."""
        trail = self.trails.get(trace_id)
        if trail:
            trail.completed_at = datetime.utcnow()
            trail.compliance_status = compliance_status

    def get_trail(self, trace_id: str) -> Optional[AuditTrail]:
        """Get audit trail by trace ID."""
        return self.trails.get(trace_id)

    def get_trail_by_query(self, query_id: str) -> Optional[AuditTrail]:
        """Get audit trail by query ID."""
        for trail in self.trails.values():
            if trail.query_id == query_id:
                return trail
        return None

    def get_recent_trails(self, limit: int = 20) -> List[AuditTrail]:
        """Get most recent audit trails."""
        sorted_trails = sorted(
            self.trails.values(),
            key=lambda t: t.started_at,
            reverse=True,
        )
        return sorted_trails[:limit]

    def get_trail_summary(self, trace_id: str) -> Optional[Dict[str, Any]]:
        """Get a human-readable summary of an audit trail."""
        trail = self.trails.get(trace_id)
        if not trail:
            return None

        return {
            "trace_id": trail.trace_id,
            "query": trail.query_summary,
            "started_at": trail.started_at.isoformat(),
            "completed_at": trail.completed_at.isoformat() if trail.completed_at else "in_progress",
            "total_time_ms": trail.total_latency_ms,
            "total_tokens": trail.total_tokens_used,
            "agents_involved": len(trail.decisions),
            "providers_used": trail.providers_used,
            "errors": trail.errors_encountered,
            "fallbacks": trail.fallbacks_used,
            "compliance": trail.compliance_status.value,
            "timeline": [
                {
                    "agent": d.agent_name.value,
                    "timestamp": d.timestamp.isoformat(),
                    "latency_ms": d.latency_ms,
                    "model": d.model_used,
                    "provider": d.provider_used,
                    "confidence": d.confidence,
                    "output": d.output_summary[:200],
                    "error": d.error,
                    "fallback": d.fallback_used,
                    "guardrails_checked": d.guardrails_checked,
                    "guardrails_triggered": d.guardrails_triggered,
                }
                for d in trail.decisions
            ],
        }

    def get_agent_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for all agents."""
        metrics: Dict[str, Dict[str, Any]] = {}

        for trail in self.trails.values():
            for d in trail.decisions:
                agent = d.agent_name.value
                if agent not in metrics:
                    metrics[agent] = {
                        "total_calls": 0,
                        "total_errors": 0,
                        "total_fallbacks": 0,
                        "avg_latency_ms": 0,
                        "avg_confidence": 0,
                        "total_tokens": 0,
                        "providers_used": {},
                    }

                m = metrics[agent]
                m["total_calls"] += 1
                if d.error:
                    m["total_errors"] += 1
                if d.fallback_used:
                    m["total_fallbacks"] += 1
                m["avg_latency_ms"] = (
                    (m["avg_latency_ms"] * (m["total_calls"] - 1) + d.latency_ms)
                    / m["total_calls"]
                )
                m["avg_confidence"] = (
                    (m["avg_confidence"] * (m["total_calls"] - 1) + d.confidence)
                    / m["total_calls"]
                )
                m["total_tokens"] += d.tokens_used

                provider = d.provider_used or "unknown"
                m["providers_used"][provider] = m["providers_used"].get(provider, 0) + 1

        # Round values
        for agent, m in metrics.items():
            m["avg_latency_ms"] = round(m["avg_latency_ms"], 2)
            m["avg_confidence"] = round(m["avg_confidence"], 3)
            m["error_rate"] = round(m["total_errors"] / max(m["total_calls"], 1), 3)
            m["fallback_rate"] = round(m["total_fallbacks"] / max(m["total_calls"], 1), 3)

        return metrics


# Singleton
audit_logger = AuditLoggerAgent()
