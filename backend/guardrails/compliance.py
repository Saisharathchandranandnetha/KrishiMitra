"""
KrishiMitra Compliance Guardian
Rule-based guardrails for agricultural recommendations.
Features: Organic compliance, pesticide safety, MRL limits, PHI enforcement, environmental impact.
"""
from typing import Dict, Any, List, Optional
from models.schemas import ComplianceCheck, ComplianceStatus
from config import BANNED_PESTICIDES, ORGANIC_PROHIBITED_INPUTS


class ComplianceEngine:
    """
    Rule-based compliance engine that validates every recommendation
    before it reaches the farmer. This is the safety layer.
    """

    def __init__(self):
        self.banned_pesticides = set(p.lower() for p in BANNED_PESTICIDES)
        self.organic_prohibited = set(i.lower() for i in ORGANIC_PROHIBITED_INPUTS)

        # Pre-Harvest Intervals (days) for common pesticides on common crops
        self.phi_database: Dict[str, Dict[str, int]] = {
            "imidacloprid": {"cotton": 30, "paddy": 21, "vegetables": 14, "default": 21},
            "chlorpyrifos": {"cotton": 21, "paddy": 14, "vegetables": 7, "default": 14},
            "neem_oil": {"cotton": 3, "paddy": 3, "vegetables": 1, "default": 3},
            "spinosad": {"cotton": 7, "paddy": 7, "vegetables": 3, "default": 7},
            "thiamethoxam": {"cotton": 21, "paddy": 14, "vegetables": 7, "default": 14},
            "acetamiprid": {"cotton": 14, "paddy": 14, "vegetables": 7, "default": 14},
            "copper_oxychloride": {"vegetables": 7, "fruits": 14, "default": 7},
            "mancozeb": {"vegetables": 14, "fruits": 21, "default": 14},
            "carbendazim": {"paddy": 14, "wheat": 21, "vegetables": 7, "default": 14},
            "trichoderma": {"default": 0},  # Biological - no PHI
            "beauveria_bassiana": {"default": 0},  # Biological - no PHI
            "bt_kurstaki": {"default": 0},  # Biological - no PHI
        }

        # MRL limits (mg/kg) for common export destinations
        self.mrl_database: Dict[str, Dict[str, float]] = {
            "imidacloprid": {"eu": 0.5, "usa": 1.0, "japan": 0.5, "india": 0.5},
            "chlorpyrifos": {"eu": 0.01, "usa": 0.1, "japan": 0.01, "india": 0.2},
            "thiamethoxam": {"eu": 0.5, "usa": 2.0, "japan": 0.3, "india": 0.3},
            "acetamiprid": {"eu": 0.3, "usa": 1.5, "japan": 0.5, "india": 0.3},
            "mancozeb": {"eu": 0.05, "usa": 7.0, "japan": 5.0, "india": 3.0},
        }

        # Organic-approved inputs
        self.organic_approved = [
            "neem_oil", "neem_cake", "trichoderma", "beauveria_bassiana",
            "bt_kurstaki", "pseudomonas_fluorescens", "panchagavya",
            "jeevamrutham", "vermicompost", "cow_dung_manure",
            "green_manure", "bone_meal", "rock_phosphate",
            "wood_ash", "copper_sulphate_bordeaux", "sulphur_dust",
            "diatomaceous_earth", "sticky_traps", "pheromone_traps",
            "light_traps", "bird_perches", "crop_rotation",
        ]

    def validate_recommendation(
        self,
        recommendation_text: str,
        pesticides_mentioned: List[str] = None,
        is_organic_farm: bool = False,
        crop: str = "",
        days_to_harvest: Optional[int] = None,
        export_destination: Optional[str] = None,
    ) -> ComplianceCheck:
        """
        Validate a complete recommendation against all compliance rules.
        Returns ComplianceCheck with status, violations, warnings, and alternatives.
        """
        checks = []
        violations = []
        warnings = []
        alternatives = []

        pesticides = pesticides_mentioned or self._extract_pesticides(recommendation_text)

        # Check 1: Banned pesticides
        banned_check = self._check_banned_pesticides(pesticides)
        checks.append({"check": "banned_pesticides", "result": banned_check["status"]})
        if banned_check["violations"]:
            violations.extend(banned_check["violations"])
            alternatives.extend(banned_check["alternatives"])

        # Check 2: Organic compliance
        organic_compliant = True
        if is_organic_farm:
            organic_check = self._check_organic_compliance(pesticides, recommendation_text)
            checks.append({"check": "organic_compliance", "result": organic_check["status"]})
            if organic_check["violations"]:
                violations.extend(organic_check["violations"])
                alternatives.extend(organic_check["alternatives"])
                organic_compliant = False

        # Check 3: PHI (Pre-Harvest Interval)
        phi_respected = True
        if days_to_harvest is not None and pesticides:
            phi_check = self._check_phi(pesticides, crop, days_to_harvest)
            checks.append({"check": "pre_harvest_interval", "result": phi_check["status"]})
            if phi_check["violations"]:
                violations.extend(phi_check["violations"])
                warnings.extend(phi_check["warnings"])
                phi_respected = False

        # Check 4: MRL limits for export
        mrl_compliant = True
        if export_destination and pesticides:
            mrl_check = self._check_mrl(pesticides, export_destination)
            checks.append({"check": "mrl_limits", "result": mrl_check["status"]})
            if mrl_check["violations"]:
                violations.extend(mrl_check["violations"])
                mrl_compliant = False

        # Check 5: Environmental impact
        env_check = self._check_environmental_impact(pesticides, recommendation_text)
        checks.append({"check": "environmental_impact", "result": env_check["status"]})
        if env_check["warnings"]:
            warnings.extend(env_check["warnings"])

        # Check 6: Dosage sanity check
        dosage_check = self._check_dosage_sanity(recommendation_text)
        checks.append({"check": "dosage_sanity", "result": dosage_check["status"]})
        if dosage_check["warnings"]:
            warnings.extend(dosage_check["warnings"])

        # Determine overall status
        if violations:
            status = ComplianceStatus.BLOCKED if any(
                v.get("severity") == "critical" for v in violations
            ) else ComplianceStatus.FLAGGED
        elif warnings:
            status = ComplianceStatus.FLAGGED
        else:
            status = ComplianceStatus.APPROVED

        return ComplianceCheck(
            status=status,
            checks_performed=checks,
            violations=violations,
            warnings=warnings,
            alternatives_suggested=alternatives,
            organic_compliant=organic_compliant,
            mrl_compliant=mrl_compliant,
            environmental_safe=env_check["status"] == "pass",
            phi_respected=phi_respected,
        )

    def _check_banned_pesticides(self, pesticides: List[str]) -> Dict[str, Any]:
        """Check if any banned pesticides are recommended."""
        violations = []
        alternatives_list = []

        for p in pesticides:
            if p.lower() in self.banned_pesticides:
                violations.append({
                    "type": "banned_pesticide",
                    "severity": "critical",
                    "substance": p,
                    "message": f"{p} is BANNED in India by CIB&RC. Must not be used.",
                })
                alternatives_list.append({
                    "instead_of": p,
                    "use": self._get_safe_alternative(p),
                    "reason": "Banned substance replaced with approved alternative",
                })

        return {
            "status": "fail" if violations else "pass",
            "violations": violations,
            "alternatives": alternatives_list,
        }

    def _check_organic_compliance(self, pesticides: List[str], text: str) -> Dict[str, Any]:
        """Check if recommendation complies with organic certification standards."""
        violations = []
        alternatives_list = []

        for p in pesticides:
            if p.lower() not in [a.lower() for a in self.organic_approved]:
                violations.append({
                    "type": "organic_violation",
                    "severity": "high",
                    "substance": p,
                    "message": f"{p} is not approved for organic farming. Using it will void organic certification.",
                })
                alternatives_list.append({
                    "instead_of": p,
                    "use": self._get_organic_alternative(p),
                    "reason": "Replaced with organic-approved input",
                })

        # Check for synthetic fertilizer mentions
        synthetic_keywords = ["urea", "dap", "mop", "npk_complex", "ammonium"]
        text_lower = text.lower()
        for keyword in synthetic_keywords:
            if keyword in text_lower:
                violations.append({
                    "type": "organic_violation",
                    "severity": "high",
                    "substance": keyword,
                    "message": f"Synthetic fertilizer '{keyword}' not allowed in organic farming.",
                })

        return {
            "status": "fail" if violations else "pass",
            "violations": violations,
            "alternatives": alternatives_list,
        }

    def _check_phi(self, pesticides: List[str], crop: str, days_to_harvest: int) -> Dict[str, Any]:
        """Check Pre-Harvest Interval compliance."""
        violations = []
        warnings = []

        for p in pesticides:
            p_lower = p.lower()
            if p_lower in self.phi_database:
                phi_data = self.phi_database[p_lower]
                required_phi = phi_data.get(crop.lower(), phi_data.get("default", 14))

                if days_to_harvest < required_phi:
                    violations.append({
                        "type": "phi_violation",
                        "severity": "high",
                        "substance": p,
                        "required_phi_days": required_phi,
                        "days_to_harvest": days_to_harvest,
                        "message": f"{p} requires {required_phi} days before harvest. Only {days_to_harvest} days remain. DO NOT APPLY.",
                    })
                elif days_to_harvest < required_phi * 1.5:
                    warnings.append({
                        "type": "phi_warning",
                        "substance": p,
                        "message": f"{p} has PHI of {required_phi} days. Harvest in {days_to_harvest} days. Apply with caution.",
                    })

        return {
            "status": "fail" if violations else "pass",
            "violations": violations,
            "warnings": warnings,
        }

    def _check_mrl(self, pesticides: List[str], destination: str) -> Dict[str, Any]:
        """Check Maximum Residue Limits for export markets."""
        violations = []
        dest = destination.lower()

        for p in pesticides:
            p_lower = p.lower()
            if p_lower in self.mrl_database:
                mrl_data = self.mrl_database[p_lower]
                limit = mrl_data.get(dest)
                india_limit = mrl_data.get("india", 999)

                if limit is not None and limit < india_limit:
                    violations.append({
                        "type": "mrl_warning",
                        "severity": "medium",
                        "substance": p,
                        "destination": destination,
                        "mrl_limit": limit,
                        "india_limit": india_limit,
                        "message": f"{p} MRL for {destination}: {limit} mg/kg (stricter than India's {india_limit} mg/kg). Use with caution for export crops.",
                    })

        return {
            "status": "fail" if violations else "pass",
            "violations": violations,
        }

    def _check_environmental_impact(self, pesticides: List[str], text: str) -> Dict[str, Any]:
        """Check for environmental impact concerns."""
        warnings = []

        # High-impact pesticides
        high_impact = {
            "chlorpyrifos": "Harmful to bees and aquatic organisms",
            "imidacloprid": "Neonicotinoid - harmful to pollinators",
            "thiamethoxam": "Neonicotinoid - harmful to pollinators",
            "fipronil": "Toxic to fish and bees",
            "lambda_cyhalothrin": "Highly toxic to aquatic organisms",
        }

        for p in pesticides:
            if p.lower() in high_impact:
                warnings.append({
                    "type": "environmental_warning",
                    "substance": p,
                    "message": high_impact[p.lower()],
                    "precaution": "Do not spray near water bodies. Avoid application during bee foraging hours.",
                })

        return {
            "status": "pass" if not warnings else "warning",
            "warnings": warnings,
        }

    def _check_dosage_sanity(self, text: str) -> Dict[str, Any]:
        """Basic sanity check for dosage mentions in recommendation text."""
        warnings = []
        # This is a simplified check - in production would use more sophisticated NLP
        text_lower = text.lower()

        # Flag if no dosage mentioned but pesticide is recommended
        if any(word in text_lower for word in ["spray", "apply", "use"]) and \
           not any(unit in text_lower for unit in ["ml", "gram", "gm", "kg", "liter", "litre", "l/acre", "ml/l"]):
            warnings.append({
                "type": "dosage_missing",
                "message": "Pesticide application recommended but no specific dosage mentioned. Always follow label instructions.",
            })

        return {
            "status": "pass" if not warnings else "warning",
            "warnings": warnings,
        }

    def _extract_pesticides(self, text: str) -> List[str]:
        """Extract pesticide names from recommendation text."""
        known_pesticides = list(self.phi_database.keys()) + list(BANNED_PESTICIDES)
        text_lower = text.lower()
        found = []
        for p in known_pesticides:
            if p.lower().replace("_", " ") in text_lower or p.lower() in text_lower:
                found.append(p)
        return list(set(found))

    def _get_safe_alternative(self, banned_pesticide: str) -> str:
        """Suggest safe alternative for a banned pesticide."""
        alternatives = {
            "endosulfan": "Neem oil or Spinosad (biological control)",
            "monocrotophos": "Imidacloprid at recommended dose or Bt (Bacillus thuringiensis)",
            "methyl_parathion": "Chlorantraniliprole or Flubendiamide",
            "phosphamidon": "Acetamiprid or Thiamethoxam at label dose",
            "carbofuran": "Fipronil granules or Neem cake",
            "paraquat_dimethyl_sulphate": "Glufosinate ammonium or manual weeding",
        }
        return alternatives.get(banned_pesticide.lower(), "Consult local agricultural officer for approved alternatives")

    def _get_organic_alternative(self, chemical: str) -> str:
        """Suggest organic alternative for a chemical input."""
        organic_alternatives = {
            "imidacloprid": "Neem oil (5ml/L) + sticky yellow traps",
            "chlorpyrifos": "Beauveria bassiana (biological) + pheromone traps",
            "urea": "Vermicompost (2 tons/acre) + Jeevamrutham",
            "dap": "Rock phosphate + PSB (Phosphate Solubilizing Bacteria)",
            "mancozeb": "Copper oxychloride (Bordeaux mix) or Trichoderma",
            "carbendazim": "Trichoderma viride (seed treatment + soil application)",
            "thiamethoxam": "Neem seed kernel extract + light traps",
        }
        return organic_alternatives.get(chemical.lower(), "Neem-based preparations + biological control agents")

    def get_organic_approved_list(self) -> List[str]:
        """Return list of organic-approved inputs."""
        return self.organic_approved.copy()


# Singleton
compliance_engine = ComplianceEngine()
