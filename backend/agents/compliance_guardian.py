"""
KrishiMitra Compliance Guardian Agent
Final validation layer - every recommendation passes through this agent
before reaching the farmer. Checks organic compliance, pesticide safety,
MRL limits, PHI, and environmental impact.
"""
import time
from typing import Tuple, Optional, Dict, Any
from models.schemas import (
    ComplianceCheck, CropDiagnosis, Advisory, ProcessedQuery,
    AgentDecision, AgentName, ComplianceStatus
)
from guardrails.compliance import compliance_engine


class ComplianceGuardianAgent:
    """
    The safety layer. Validates ALL recommendations against regulatory rules.
    Can BLOCK recommendations that would harm the farmer or environment.
    """

    async def validate(
        self,
        diagnosis: Optional[CropDiagnosis],
        advisory_text: str = "",
        is_organic: bool = False,
        crop: str = "",
        days_to_harvest: Optional[int] = None,
        export_destination: Optional[str] = None,
    ) -> Tuple[ComplianceCheck, AgentDecision]:
        """Validate recommendations against all compliance rules."""
        start_time = time.time()
        decision = AgentDecision(agent_name=AgentName.COMPLIANCE_GUARDIAN)

        try:
            # Extract pesticides from diagnosis
            pesticides = []
            if diagnosis:
                for treatment in diagnosis.treatments + diagnosis.organic_treatments:
                    name = treatment.get("name", "") if isinstance(treatment, dict) else str(treatment)
                    if name:
                        pesticides.append(name)

            # Run compliance engine
            check = compliance_engine.validate_recommendation(
                recommendation_text=advisory_text,
                pesticides_mentioned=pesticides,
                is_organic_farm=is_organic,
                crop=crop,
                days_to_harvest=days_to_harvest,
                export_destination=export_destination,
            )

            # If blocked, modify the diagnosis to remove violating treatments
            if check.status == ComplianceStatus.BLOCKED and diagnosis:
                diagnosis = self._remove_blocked_treatments(diagnosis, check)

            decision.confidence = 0.95  # Rule-based engine is highly reliable
            decision.latency_ms = (time.time() - start_time) * 1000
            decision.output_summary = (
                f"Compliance: {check.status.value}. "
                f"Checks: {len(check.checks_performed)}. "
                f"Violations: {len(check.violations)}. "
                f"Warnings: {len(check.warnings)}"
            )
            decision.guardrails_checked = [c["check"] for c in check.checks_performed]
            decision.guardrails_triggered = [
                v["type"] for v in check.violations
            ] + [w["type"] for w in check.warnings]

            return check, decision

        except Exception as e:
            decision.error = str(e)
            decision.latency_ms = (time.time() - start_time) * 1000
            # On error, apply maximum caution
            return ComplianceCheck(
                status=ComplianceStatus.FLAGGED,
                warnings=[{
                    "type": "compliance_engine_error",
                    "message": "Compliance check encountered an error. Recommendations may not be fully validated. Please consult local agricultural officer.",
                }],
            ), decision

    def _remove_blocked_treatments(
        self, diagnosis: CropDiagnosis, check: ComplianceCheck
    ) -> CropDiagnosis:
        """Remove treatments that violated compliance rules."""
        blocked_substances = set()
        for violation in check.violations:
            if violation.get("substance"):
                blocked_substances.add(violation["substance"].lower())

        # Filter treatments
        diagnosis.treatments = [
            t for t in diagnosis.treatments
            if not any(
                blocked.lower() in (t.get("name", "") if isinstance(t, dict) else str(t)).lower()
                for blocked in blocked_substances
            )
        ]

        # Add alternatives from compliance check
        for alt in check.alternatives_suggested:
            diagnosis.treatments.append({
                "name": alt.get("use", ""),
                "dose": "As per label",
                "method": "Consult local expert",
                "type": "compliance_alternative",
                "note": f"Suggested as safe alternative for {alt.get('instead_of', 'blocked substance')}",
            })

        return diagnosis

    async def validate_full_advisory(
        self, advisory: Advisory
    ) -> Tuple[ComplianceCheck, AgentDecision]:
        """Validate a complete advisory before sending to farmer."""
        # Collect all text for checking
        all_text = advisory.summary + " ".join(
            s.content for s in advisory.sections
        )

        return await self.validate(
            diagnosis=advisory.crop_diagnosis,
            advisory_text=all_text,
            crop=advisory.crop_diagnosis.disease_name if advisory.crop_diagnosis else "",
        )


# Singleton
compliance_guardian = ComplianceGuardianAgent()
