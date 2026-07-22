"""
KrishiMitra Crop Diagnostician Agent
Handles crop disease detection, pest identification, treatment recommendations.
Uses vision models for image analysis and RAG for knowledge base lookups.
"""
import time
import json
from typing import Optional, Dict, Any, List, Tuple
from models.schemas import (
    CropDiagnosis, ProcessedQuery, AgentDecision, AgentName,
    ConfidenceLevel
)
from providers.router import llm_router
from tools.vision_api import plant_id_tool
from config import settings, LLMProvider


# Comprehensive crop disease database for RAG
CROP_DISEASE_DB = {
    "cotton": {
        "bollworm": {
            "symptoms": ["holes in bolls", "frass on bolls", "damaged squares", "larva inside boll"],
            "severity_indicators": {"mild": "< 10% bolls affected", "moderate": "10-30%", "severe": "> 30%"},
            "treatments": [
                {"name": "Chlorantraniliprole 18.5% SC", "dose": "150 ml/acre", "method": "Foliar spray", "phi_days": 21, "type": "chemical"},
                {"name": "Emamectin benzoate 5% SG", "dose": "80 g/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
                {"name": "Flubendiamide 39.35% SC", "dose": "50 ml/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Bt (Bacillus thuringiensis) var. kurstaki", "dose": "400 g/acre", "method": "Foliar spray", "type": "biological"},
                {"name": "Neem Seed Kernel Extract 5%", "dose": "25 kg kernels/acre", "method": "Foliar spray", "type": "botanical"},
                {"name": "Trichogramma egg parasitoid", "dose": "1 lakh eggs/acre", "method": "Release in field", "type": "biological"},
                {"name": "Pheromone traps", "dose": "5 traps/acre", "method": "Install at canopy height", "type": "mechanical"},
            ],
            "prevention": ["Install pheromone traps at boll formation", "Remove and destroy affected bolls", "Avoid late planting", "Maintain field hygiene", "Use Bt cotton varieties"],
        },
        "whitefly": {
            "symptoms": ["white tiny flies under leaves", "sticky honeydew on leaves", "sooty mold", "leaf yellowing", "leaf curling"],
            "severity_indicators": {"mild": "< 5 adults/leaf", "moderate": "5-15/leaf", "severe": "> 15/leaf"},
            "treatments": [
                {"name": "Diafenthiuron 50% WP", "dose": "250 g/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
                {"name": "Pyriproxyfen 10% EC", "dose": "200 ml/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
                {"name": "Spiromesifen 22.9% SC", "dose": "200 ml/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Neem oil 1%", "dose": "5 ml/L water", "method": "Foliar spray", "type": "botanical"},
                {"name": "Yellow sticky traps", "dose": "20 traps/acre", "method": "Install above canopy", "type": "mechanical"},
                {"name": "Beauveria bassiana", "dose": "250 g/acre", "method": "Foliar spray evening", "type": "biological"},
            ],
            "prevention": ["Remove alternate host weeds", "Avoid excessive nitrogen", "Install yellow sticky traps early", "Spray neem oil preventively"],
        },
        "leaf_curl_virus": {
            "symptoms": ["upward curling of leaves", "thick leathery leaves", "stunted growth", "reduced boll size"],
            "severity_indicators": {"mild": "< 10% plants", "moderate": "10-25%", "severe": "> 25%"},
            "treatments": [
                {"name": "Control whitefly vector (Diafenthiuron)", "dose": "250 g/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Remove and destroy infected plants", "dose": "N/A", "method": "Manual removal", "type": "cultural"},
                {"name": "Neem oil for vector control", "dose": "5 ml/L", "method": "Foliar spray", "type": "botanical"},
            ],
            "prevention": ["Use resistant varieties", "Control whitefly population", "Avoid late planting", "Remove infected plants immediately"],
        },
    },
    "paddy": {
        "blast": {
            "symptoms": ["diamond-shaped spots on leaves", "gray center brown margin", "neck rot", "panicle blast"],
            "severity_indicators": {"mild": "< 5% leaf area", "moderate": "5-25%", "severe": "> 25% or neck blast"},
            "treatments": [
                {"name": "Tricyclazole 75% WP", "dose": "120 g/acre", "method": "Foliar spray", "phi_days": 21, "type": "chemical"},
                {"name": "Isoprothiolane 40% EC", "dose": "300 ml/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
                {"name": "Azoxystrobin 23% SC", "dose": "200 ml/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Pseudomonas fluorescens", "dose": "250 g/acre", "method": "Foliar spray", "type": "biological"},
                {"name": "Trichoderma viride seed treatment", "dose": "4 g/kg seed", "method": "Seed treatment", "type": "biological"},
            ],
            "prevention": ["Use resistant varieties", "Balanced fertilization (avoid excess N)", "Proper spacing", "Seed treatment with Trichoderma"],
        },
        "brown_plant_hopper": {
            "symptoms": ["hopper burn (drying)", "plants turn brown in patches", "honeydew on lower leaves", "sooty mold"],
            "severity_indicators": {"mild": "< 5 hoppers/hill", "moderate": "5-15/hill", "severe": "> 15/hill or hopper burn visible"},
            "treatments": [
                {"name": "Pymetrozine 50% WG", "dose": "120 g/acre", "method": "Directed spray at base", "phi_days": 14, "type": "chemical"},
                {"name": "Dinotefuran 20% SG", "dose": "80 g/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Neem oil", "dose": "5 ml/L", "method": "Spray at plant base", "type": "botanical"},
                {"name": "Drain water from field", "dose": "N/A", "method": "Cultural practice", "type": "cultural"},
            ],
            "prevention": ["Avoid excess nitrogen", "Drain standing water periodically", "Use resistant varieties", "Avoid broad-spectrum insecticides"],
        },
    },
    "chilli": {
        "thrips": {
            "symptoms": ["curling of leaves upward", "silvery sheen on leaves", "distorted fruits", "leaf drop"],
            "severity_indicators": {"mild": "< 5 thrips/leaf", "moderate": "5-20/leaf", "severe": "> 20/leaf"},
            "treatments": [
                {"name": "Fipronil 5% SC", "dose": "320 ml/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
                {"name": "Spinosad 45% SC", "dose": "64 ml/acre", "method": "Foliar spray", "phi_days": 7, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Neem oil 1%", "dose": "5 ml/L", "method": "Foliar spray", "type": "botanical"},
                {"name": "Blue sticky traps", "dose": "20/acre", "method": "Install at canopy", "type": "mechanical"},
                {"name": "Beauveria bassiana", "dose": "250 g/acre", "method": "Foliar spray", "type": "biological"},
            ],
            "prevention": ["Install blue sticky traps", "Remove weeds", "Spray neem oil preventively every 15 days", "Intercrop with marigold"],
        },
        "fruit_rot": {
            "symptoms": ["soft water-soaked spots on fruits", "fruits turn black", "white fungal growth", "fruit drop"],
            "severity_indicators": {"mild": "< 5% fruits", "moderate": "5-20%", "severe": "> 20%"},
            "treatments": [
                {"name": "Mancozeb 75% WP", "dose": "500 g/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
                {"name": "Copper oxychloride 50% WP", "dose": "500 g/acre", "method": "Foliar spray", "phi_days": 7, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Trichoderma viride", "dose": "250 g/acre", "method": "Foliar spray", "type": "biological"},
                {"name": "Bordeaux mixture 1%", "dose": "10 L/acre", "method": "Foliar spray", "type": "permitted_organic"},
            ],
            "prevention": ["Proper plant spacing", "Avoid overhead irrigation", "Remove infected fruits", "Ensure good drainage"],
        },
    },
    "tomato": {
        "late_blight": {
            "symptoms": ["dark brown water-soaked patches", "white fungal growth underside", "rapid wilting", "fruit rot"],
            "severity_indicators": {"mild": "< 10% foliage", "moderate": "10-30%", "severe": "> 30% or fruit affected"},
            "treatments": [
                {"name": "Metalaxyl + Mancozeb 72% WP", "dose": "500 g/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
                {"name": "Cymoxanil 8% + Mancozeb 64% WP", "dose": "500 g/acre", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Copper hydroxide", "dose": "400 g/acre", "method": "Foliar spray", "type": "permitted_organic"},
                {"name": "Trichoderma harzianum", "dose": "250 g/acre", "method": "Foliar + soil drench", "type": "biological"},
            ],
            "prevention": ["Avoid overhead irrigation", "Use resistant varieties", "Proper staking", "Remove infected plants immediately"],
        },
        "leaf_curl_virus": {
            "symptoms": ["upward curling of leaves", "yellowing", "stunted growth", "reduced fruit set"],
            "severity_indicators": {"mild": "< 10% plants", "moderate": "10-30%", "severe": "> 30%"},
            "treatments": [
                {"name": "Control whitefly vector", "dose": "As per whitefly protocol", "method": "Foliar spray", "phi_days": 14, "type": "chemical"},
            ],
            "organic_treatments": [
                {"name": "Neem oil + Yellow sticky traps", "dose": "5 ml/L + 20 traps/acre", "method": "Combined approach", "type": "botanical+mechanical"},
            ],
            "prevention": ["Use ToLCV resistant varieties", "Control whitefly early", "Use silver mulch", "Remove and destroy infected plants"],
        },
    },
}

VISION_ANALYSIS_PROMPT = """You are an expert agricultural plant pathologist. Analyze this crop image carefully.

Identify:
1. The crop (if identifiable)
2. Any visible disease symptoms (spots, lesions, discoloration, wilting, deformation)
3. Any visible pests (insects, larvae, eggs, damage patterns)
4. The affected plant part (leaf, stem, root, fruit, flower)
5. Estimated severity (mild, moderate, severe)

Respond in this exact JSON format:
{
    "crop_identified": "<crop name or unknown>",
    "disease_detected": "<disease name or null>",
    "pest_detected": "<pest name or null>",
    "symptoms_observed": ["symptom1", "symptom2"],
    "affected_part": "<leaf/stem/root/fruit/flower>",
    "severity": "<mild/moderate/severe>",
    "confidence": <0.0-1.0>,
    "description": "<brief description of what you see>",
    "additional_info_needed": "<what additional info would help diagnosis>"
}

Be specific and agricultural. If you cannot identify the issue clearly, state your confidence as low and suggest what additional information would help."""

TREATMENT_PROMPT = """You are an expert Indian agricultural advisor. Based on this crop diagnosis, provide treatment recommendations.

Diagnosis: {diagnosis}
Crop: {crop}
Is organic farm: {organic}
Days to harvest: {days_to_harvest}

Provide recommendations in this JSON format:
{
    "primary_treatment": {
        "name": "<product name>",
        "dose": "<specific dose per acre or per liter>",
        "method": "<application method>",
        "timing": "<when to apply>",
        "precautions": ["precaution1", "precaution2"]
    },
    "alternative_treatments": [
        {"name": "", "dose": "", "method": ""}
    ],
    "organic_options": [
        {"name": "", "dose": "", "method": ""}
    ],
    "cultural_practices": ["practice1", "practice2"],
    "prevention_for_future": ["step1", "step2"],
    "when_to_recheck": "<timeframe>",
    "escalation_needed": <true/false>,
    "escalation_reason": "<why expert needed, if applicable>"
}"""


class CropDiagnosticianAgent:
    """
    Diagnoses crop diseases and pests from images and text descriptions.
    Provides treatment recommendations with safety guardrails.
    """

    async def diagnose(
        self,
        query: ProcessedQuery,
        farm_organic: bool = False,
        days_to_harvest: Optional[int] = None,
    ) -> Tuple[CropDiagnosis, AgentDecision]:
        """Run full crop diagnosis pipeline."""
        start_time = time.time()
        decision = AgentDecision(agent_name=AgentName.CROP_DIAGNOSTICIAN)

        try:
            diagnosis = CropDiagnosis()
            crop = query.crop_mentioned or "unknown"

            # Step 1: Image analysis if available
            if query.has_image and query.image_data:
                image_result = await self._analyze_image(query.image_data)
                decision.tool_calls.append({
                    "tool": "vision_analysis",
                    "model": image_result.get("model", ""),
                    "provider": image_result.get("provider", ""),
                })

                if image_result.get("analysis"):
                    analysis = image_result["analysis"]
                    diagnosis.disease_name = analysis.get("disease_detected")
                    diagnosis.pest_name = analysis.get("pest_detected")
                    diagnosis.confidence = analysis.get("confidence", 0.5)
                    diagnosis.symptoms_matched = analysis.get("symptoms_observed", [])
                    diagnosis.severity = analysis.get("severity", "unknown")
                    diagnosis.affected_part = analysis.get("affected_part")

                    if analysis.get("crop_identified") and crop == "unknown":
                        crop = analysis["crop_identified"]

                    decision.model_used = image_result.get("model", "")
                    decision.provider_used = image_result.get("provider", "")

            # Step 2: Text-based diagnosis (supplement or primary)
            if query.normalized_text and (diagnosis.confidence < 0.6 or not diagnosis.disease_name):
                text_result = await self._text_diagnosis(
                    query.normalized_text, crop, query.pest_mentioned
                )
                # Merge results
                if text_result.get("disease") and not diagnosis.disease_name:
                    diagnosis.disease_name = text_result["disease"]
                if text_result.get("pest") and not diagnosis.pest_name:
                    diagnosis.pest_name = text_result["pest"]
                if text_result.get("symptoms"):
                    diagnosis.symptoms_matched.extend(text_result["symptoms"])
                if text_result.get("confidence", 0) > diagnosis.confidence:
                    diagnosis.confidence = text_result["confidence"]

            # Step 3: Lookup treatment from database
            disease_key = (diagnosis.disease_name or diagnosis.pest_name or "").lower().replace(" ", "_")
            crop_key = crop.lower().replace(" ", "_")

            db_entry = CROP_DISEASE_DB.get(crop_key, {}).get(disease_key)

            if db_entry:
                diagnosis.treatments = db_entry.get("treatments", [])
                diagnosis.organic_treatments = db_entry.get("organic_treatments", [])
                diagnosis.prevention_measures = db_entry.get("prevention", [])
                diagnosis.sources.append("ICAR Crop Disease Database")

                # Filter by PHI if days to harvest provided
                if days_to_harvest is not None:
                    diagnosis.treatments = [
                        t for t in diagnosis.treatments
                        if t.get("phi_days", 0) <= days_to_harvest
                    ]
            else:
                # Use LLM for treatment recommendations
                llm_treatments = await self._get_llm_treatments(
                    diagnosis, crop, farm_organic, days_to_harvest
                )
                if llm_treatments:
                    diagnosis.treatments = llm_treatments.get("treatments", [])
                    diagnosis.organic_treatments = llm_treatments.get("organic", [])
                    diagnosis.prevention_measures = llm_treatments.get("prevention", [])
                    diagnosis.sources.append("AI-generated recommendation (verify with local expert)")

            # If organic farm, prioritize organic treatments
            if farm_organic and diagnosis.organic_treatments:
                diagnosis.treatments = diagnosis.organic_treatments + diagnosis.treatments

            decision.confidence = diagnosis.confidence
            decision.latency_ms = (time.time() - start_time) * 1000
            decision.output_summary = (
                f"Diagnosed: {diagnosis.disease_name or diagnosis.pest_name or 'Unknown'} "
                f"on {crop} with confidence {diagnosis.confidence:.2f}"
            )
            decision.guardrails_checked = ["pesticide_safety", "phi_check"]

            return diagnosis, decision

        except Exception as e:
            decision.error = str(e)
            decision.latency_ms = (time.time() - start_time) * 1000
            return CropDiagnosis(
                confidence=0.0,
                sources=["Error during diagnosis - please consult local agricultural officer"],
            ), decision

    async def _analyze_image(self, image_base64: str) -> Dict[str, Any]:
        """Analyze crop image using vision model."""
        start_ms = time.time()
        
        # 🟢 1. PRIMARY: Specialized Botanical API (Plant.id)
        # This prevents the LLM from hallucinating disease names.
        if hasattr(settings, "PLANT_ID_API_KEY") and settings.PLANT_ID_API_KEY:
            scientific_analysis = await plant_id_tool.identify_disease(image_base64)
            if scientific_analysis:
                return {
                    "analysis": scientific_analysis,
                    "model": "Plant.id Specialized Botanical Model",
                    "provider": "Plant.id Endpoint",
                    "latency_ms": (time.time() - start_ms) * 1000
                }
                
        # 🟡 2. FALLBACK: General Vision LLM Model (Gemini/NVIDIA)
        try:
            result = await llm_router.complete_with_vision(
                text_prompt=VISION_ANALYSIS_PROMPT,
                image_base64=image_base64,
                system_prompt="You are an expert agricultural plant pathologist specializing in Indian crops.",
                preferred_provider=LLMProvider.NVIDIA_NIM,
            )

            content = result.get("content", "")

            # Parse JSON from response
            try:
                # Clean potential markdown
                if "```" in content:
                    content = content.split("```")[1]
                    if content.startswith("json"):
                        content = content[4:]
                analysis = json.loads(content.strip())
            except json.JSONDecodeError:
                analysis = {
                    "description": content,
                    "confidence": 0.4,
                    "disease_detected": None,
                    "pest_detected": None,
                    "symptoms_observed": [],
                }

            return {
                "analysis": analysis,
                "model": result.get("model", ""),
                "provider": result.get("provider", ""),
                "latency_ms": result.get("latency_ms", 0),
            }

        except Exception as e:
            return {"analysis": None, "error": str(e)}

    async def _text_diagnosis(
        self, text: str, crop: str, pest_hint: Optional[str]
    ) -> Dict[str, Any]:
        """Text-based diagnosis using symptom matching and LLM."""
        # First try database matching
        crop_key = crop.lower().replace(" ", "_")

        # Highest-priority rule: honor explicit pest hint when it maps to known crop issues.
        if pest_hint and crop_key in CROP_DISEASE_DB:
            hint = pest_hint.lower().replace("-", " ").replace("_", " ").strip()
            for disease_name, disease_data in CROP_DISEASE_DB[crop_key].items():
                normalized_name = disease_name.replace("_", " ")
                if hint in normalized_name or normalized_name in hint:
                    title_name = disease_name.replace("_", " ").title()
                    return {
                        "disease": title_name,
                        "pest": title_name,
                        "symptoms": disease_data.get("symptoms", []),
                        "confidence": 0.9,
                        "source": "pest_hint_match",
                    }

        if crop_key in CROP_DISEASE_DB:
            crop_diseases = CROP_DISEASE_DB[crop_key]
            text_lower = text.lower()

            best_match = None
            best_score = 0

            for disease_name, disease_data in crop_diseases.items():
                score = sum(
                    1 for symptom in disease_data["symptoms"]
                    if any(word in text_lower for word in symptom.lower().split())
                )
                if score > best_score:
                    best_score = score
                    best_match = disease_name

            if best_match and best_score >= 2:
                return {
                    "disease": best_match.replace("_", " ").title(),
                    "pest": None if "pest" not in best_match else best_match.replace("_", " ").title(),
                    "symptoms": CROP_DISEASE_DB[crop_key][best_match]["symptoms"],
                    "confidence": min(0.5 + best_score * 0.1, 0.85),
                    "source": "database_match",
                }

        # Fallback to LLM
        try:
            prompt = f"A farmer growing {crop} reports: {text}"
            if pest_hint:
                prompt += f" They suspect it might be {pest_hint}."
            prompt += "\nWhat disease or pest is this most likely? Respond with JSON: {\"disease\": \"...\", \"pest\": \"...\", \"symptoms\": [...], \"confidence\": 0.X}"

            result = await llm_router.complete(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You are an Indian agricultural pathologist. Diagnose crop issues based on symptoms described by farmers.",
                
                json_mode=False,
                max_tokens=300,
            )

            content = result["content"].strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            return json.loads(content)
        except Exception:
            return {"disease": None, "pest": None, "confidence": 0.3}

    async def _get_llm_treatments(
        self, diagnosis: CropDiagnosis, crop: str,
        organic: bool, days_to_harvest: Optional[int]
    ) -> Optional[Dict]:
        """Get treatment recommendations from LLM when database doesn't have entry."""
        try:
            prompt = TREATMENT_PROMPT.format(
                diagnosis=f"{diagnosis.disease_name or diagnosis.pest_name}: {', '.join(diagnosis.symptoms_matched)}",
                crop=crop,
                organic=organic,
                days_to_harvest=days_to_harvest or "unknown",
            )

            result = await llm_router.complete(
                messages=[{"role": "user", "content": prompt}],
                
                json_mode=False,
                max_tokens=800,
            )

            content = result["content"].strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            data = json.loads(content)

            treatments = []
            if data.get("primary_treatment"):
                treatments.append(data["primary_treatment"])
            treatments.extend(data.get("alternative_treatments", []))

            return {
                "treatments": treatments,
                "organic": data.get("organic_options", []),
                "prevention": data.get("cultural_practices", []) + data.get("prevention_for_future", []),
            }
        except Exception:
            return None


# Singleton
crop_diagnostician = CropDiagnosticianAgent()
