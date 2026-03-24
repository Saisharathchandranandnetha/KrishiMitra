"""
KrishiMitra Scheme Advisor Agent
Matches farmer profiles to government schemes, checks eligibility, provides application guidance.
"""
import time
import json
from typing import Tuple, Optional, List
from models.schemas import (
    SchemeAnalysis, SchemeMatch, ProcessedQuery, AgentDecision, AgentName,
    UserProfile, FarmProfile
)
from providers.router import llm_router
from config import settings, LLMProvider, GOVERNMENT_SCHEMES
from db.vector_store import vector_store


# Extended scheme database
SCHEMES_DATABASE = {
    **GOVERNMENT_SCHEMES,
    "rythu_bandhu": {
        "name": "Rythu Bandhu (Telangana)",
        "benefit": "INR 10,000/acre/year for crop investment",
        "eligibility": "All farmers with pattadar passbook in Telangana",
        "states": ["telangana"],
        "application": ["Visit MeeSeva center", "Carry pattadar passbook", "Aadhaar card", "Bank passbook"],
    },
    "rythu_bharosa": {
        "name": "YSR Rythu Bharosa (Andhra Pradesh)",
        "benefit": "INR 13,500/year in 3 installments",
        "eligibility": "All farmer families in Andhra Pradesh",
        "states": ["andhra_pradesh"],
        "application": ["Visit village secretariat", "Land records", "Aadhaar", "Bank account"],
    },
    "pm_kusum": {
        "name": "PM-KUSUM (Solar Pumps)",
        "benefit": "60% subsidy on solar pumps up to 7.5 HP",
        "eligibility": "Farmers with agricultural connection or diesel pumps",
        "application": ["Apply online via state portal", "Land documents", "Existing pump details"],
    },
    "nfsm": {
        "name": "National Food Security Mission",
        "benefit": "Subsidized seeds, micronutrients, farm machinery",
        "eligibility": "Farmers in NFSM districts growing pulse/cereals/oilseeds",
        "application": ["Contact District Agriculture Officer", "Land records", "Crop plan"],
    },
    "nmsa": {
        "name": "National Mission for Sustainable Agriculture",
        "benefit": "Support for climate-resilient farming practices",
        "eligibility": "All farmers willing to adopt sustainable practices",
        "application": ["Contact block-level agriculture office", "Farm details"],
    },
    "pkvy": {
        "name": "Paramparagat Krishi Vikas Yojana (Organic)",
        "benefit": "INR 50,000/hectare over 3 years for organic conversion",
        "eligibility": "Farmer groups (minimum 20 farmers, 20 hectares) willing to convert to organic",
        "application": ["Form farmer group", "Apply through District Agriculture Officer", "Organic conversion plan"],
    },
    "micro_irrigation": {
        "name": "PM Micro Irrigation Fund",
        "benefit": "Up to 55% subsidy on drip/sprinkler systems",
        "eligibility": "All farmers; higher subsidy for small/marginal/SC/ST",
        "application": ["Apply online via state horticulture portal", "Land documents", "Quotation from approved supplier"],
    },
    "agri_infra_fund": {
        "name": "Agriculture Infrastructure Fund",
        "benefit": "3% interest subvention on loans up to 2 crore for agri infrastructure",
        "eligibility": "Farmers, FPOs, agri-entrepreneurs for warehouses, cold storage, processing units",
        "application": ["Apply online via agriinfra.dac.gov.in", "Project report", "Bank loan application"],
    },
    "e_nam": {
        "name": "e-NAM (National Agriculture Market)",
        "benefit": "Online trading platform connecting to 1,000+ mandis",
        "eligibility": "All farmers with produce to sell",
        "application": ["Register at enam.gov.in", "Aadhaar", "Bank account", "Quality testing at e-NAM mandi"],
    },
}


class SchemeAdvisorAgent:
    """Matches farmers to government schemes and guides applications using RAG."""
    
    def __init__(self):
        self._db_initialized = False

    async def analyze(
        self,
        query: ProcessedQuery,
        user_profile: Optional[UserProfile] = None,
        farm_profile: Optional[FarmProfile] = None,
    ) -> Tuple[SchemeAnalysis, AgentDecision]:
        """Match farmer profile to eligible schemes."""
        start_time = time.time()
        decision = AgentDecision(agent_name=AgentName.SCHEME_ADVISOR)

        try:
            # Initialize Vector DB dynamically on first request
            if not self._db_initialized:
                vector_store.initialize_schemes(SCHEMES_DATABASE)
                self._db_initialized = True

            # Build farmer profile from available data
            profile = self._build_profile(query, user_profile, farm_profile)

            # RAG Search: Query the Vector Database for the top 5 most mathematically relevant schemes
            search_query = query.normalized_text or f"farming schemes for {profile['state']} {query.crop_mentioned or 'agriculture'}"
            rag_matched_ids = vector_store.search(search_query, n_results=5)

            # Match and filter those specific RAG schemes against farmer eligibility
            matches = self._match_schemes(profile, rag_matched_ids)

            # Enhance with LLM for specific query
            if query.normalized_text and query.query_type.value == "scheme_query":
                enhanced = await self._enhance_with_llm(query.normalized_text, matches, profile)
                if enhanced:
                    matches = enhanced

            # Calculate total potential benefit
            total_benefit = self._estimate_total_benefit(matches, profile)

            # Sort by relevance
            matches.sort(key=lambda m: (
                0 if m.eligibility_status == "eligible" else
                1 if m.eligibility_status == "likely_eligible" else 2
            ))

            analysis = SchemeAnalysis(
                matched_schemes=matches,
                total_potential_benefit=total_benefit,
                priority_scheme=matches[0] if matches else None,
                sources=["Ministry of Agriculture (agriculture.gov.in)", "State Agriculture Departments"],
            )

            decision.confidence = 0.75
            decision.latency_ms = (time.time() - start_time) * 1000
            
            scheme_names = [m.scheme_name for m in matches[:2]]
            decision.output_summary = (
                f"Matched {len(matches)} local government schemes (e.g. {', '.join(scheme_names)}). "
                f"Total potential benefit: {total_benefit}. "
            )
            decision.guardrails_checked = ["eligibility_disclaimer"]

            return analysis, decision

        except Exception as e:
            decision.error = str(e)
            decision.latency_ms = (time.time() - start_time) * 1000
            return SchemeAnalysis(
                sources=["Error matching schemes - visit local agriculture office for guidance"],
            ), decision

    def _build_profile(
        self, query: ProcessedQuery,
        user: Optional[UserProfile], farm: Optional[FarmProfile]
    ) -> dict:
        """Build farmer profile from available data."""
        return {
            "state": (query.location and query.location.state) or
                     (user and user.state) or "telangana",
            "district": (query.location and query.location.district) or
                        (user and user.district) or "",
            "land_hectares": (farm and farm.area_hectares) or 1.5,
            "crops": (farm and farm.current_crops) or
                     ([query.crop_mentioned] if query.crop_mentioned else []),
            "category": (user and user.category) or "small",  # small, marginal, medium
            "organic": (farm and farm.organic_certified) or False,
            "irrigation": (farm and farm.irrigation_type) or "rainfed",
        }

    def _match_schemes(self, profile: dict, matched_ids: Optional[List[str]] = None) -> List[SchemeMatch]:
        """Match schemes based on farmer profile and RAG Vector Search."""
        matches = []
        
        # If RAG returned specific IDs, prioritize those. Otherwise check all.
        scheme_set = {id: SCHEMES_DATABASE[id] for id in matched_ids if id in SCHEMES_DATABASE} if matched_ids else SCHEMES_DATABASE

        for scheme_id, scheme_data in scheme_set.items():
            # Check state-specific schemes
            if "states" in scheme_data:
                state = profile["state"].lower().replace(" ", "_")
                if state not in scheme_data["states"]:
                    continue

            # Check exclusions
            excluded = False
            if "exclusions" in scheme_data:
                for exc in scheme_data["exclusions"]:
                    if exc == "income_tax_payers" and profile.get("category") == "large":
                        excluded = True
                    if exc == "institutional_landholders":
                        pass  # Assume individual farmer

            if excluded:
                continue

            # Build match
            eligibility = "likely_eligible"
            reasoning_parts = []

            # PM-KISAN: Almost all farmers eligible
            if scheme_id == "pm_kisan":
                eligibility = "eligible" if profile["land_hectares"] > 0 else "check_required"
                reasoning_parts.append("Available to all farmer families with cultivable land")

            # PMFBY: Need crop-specific check
            elif scheme_id == "pmfby":
                eligibility = "likely_eligible"
                reasoning_parts.append(f"Available for farmers growing notified crops")
                if profile["crops"]:
                    reasoning_parts.append(f"Your crops: {', '.join(profile['crops'])}")

            # Organic schemes
            elif scheme_id == "pkvy":
                if profile["organic"]:
                    eligibility = "eligible"
                    reasoning_parts.append("Your farm is organic-certified - you qualify")
                else:
                    eligibility = "likely_eligible"
                    reasoning_parts.append("Requires forming a group of 20+ farmers for organic conversion")

            # Micro irrigation
            elif scheme_id == "micro_irrigation":
                if profile["irrigation"] in ["rainfed", "borewell"]:
                    eligibility = "eligible"
                    reasoning_parts.append("Higher subsidy (55%) for small/marginal farmers")
                else:
                    eligibility = "likely_eligible"

            else:
                reasoning_parts.append(scheme_data.get("eligibility", "Check with local office"))

            # Application steps
            app_steps = scheme_data.get("application", [])
            if not app_steps:
                app_steps = ["Contact District Agriculture Officer", "Carry land documents and Aadhaar"]

            # Required documents (common)
            docs = ["Aadhaar Card", "Land Records / Pattadar Passbook", "Bank Passbook (for DBT)"]
            if scheme_id == "pmfby":
                docs.extend(["Crop sowing certificate from Patwari", "Premium amount"])
            if scheme_id == "pkvy":
                docs.extend(["Group formation documents", "Organic conversion plan"])

            matches.append(SchemeMatch(
                scheme_id=scheme_id,
                scheme_name=scheme_data["name"],
                benefit=scheme_data.get("benefit", "Contact local office for details"),
                eligibility_status=eligibility,
                eligibility_reasoning=" | ".join(reasoning_parts),
                application_steps=app_steps if isinstance(app_steps, list) else [app_steps],
                required_documents=docs,
            ))

        return matches

    def _estimate_total_benefit(self, matches: List[SchemeMatch], profile: dict) -> str:
        """Estimate total annual benefit from all matched schemes."""
        total = 0

        for m in matches:
            if m.eligibility_status in ["eligible", "likely_eligible"]:
                if "pm_kisan" in m.scheme_id:
                    total += 6000
                elif "rythu_bandhu" in m.scheme_id:
                    total += int(profile.get("land_hectares", 1) * 2.47 * 10000)  # per acre
                elif "rythu_bharosa" in m.scheme_id:
                    total += 13500
                elif "pkvy" in m.scheme_id and profile.get("organic"):
                    total += int(profile.get("land_hectares", 1) * 50000 / 3)  # per year over 3 years
                elif "micro_irrigation" in m.scheme_id:
                    total += 50000  # Approximate subsidy value

        if total > 0:
            return f"Up to INR {total:,}/year from matched schemes"
        return "Multiple benefits available - check individual scheme details"

    async def _enhance_with_llm(
        self, query: str, matches: List[SchemeMatch], profile: dict
    ) -> Optional[List[SchemeMatch]]:
        """Use LLM to enhance scheme recommendations for specific queries."""
        try:
            schemes_summary = "\n".join([
                f"- {m.scheme_name}: {m.benefit} (Status: {m.eligibility_status})"
                for m in matches[:8]
            ])

            prompt = (
                f"Farmer's question: {query}\n\n"
                f"Farmer profile: {json.dumps(profile, default=str)}\n\n"
                f"Matched schemes:\n{schemes_summary}\n\n"
                f"Based on the farmer's specific question, which schemes are most relevant? "
                f"Provide brief, actionable guidance. Focus on immediate next steps."
            )

            result = await llm_router.complete(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You are an Indian agricultural scheme advisor. Give practical, specific guidance about government schemes for farmers.",
                
                max_tokens=500,
            )

            # Don't replace matches, just enhance the top ones with better reasoning
            if result["content"]:
                for match in matches[:3]:
                    match.eligibility_reasoning += f" | AI Note: {result['content'][:200]}"

            return matches
        except Exception:
            return None


# Singleton
scheme_advisor = SchemeAdvisorAgent()
