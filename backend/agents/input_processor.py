"""
KrishiMitra Input Processor Agent
Handles all input modalities: voice transcription, image processing,
language detection, intent classification, entity extraction.
"""
import time
from typing import Optional, Dict, Any
from datetime import datetime
from models.schemas import (
    QueryInput, ProcessedQuery, QueryType, Language,
    Location, AgentDecision, AgentName
)
from providers.router import llm_router
from config import settings, LLMProvider
import re

# Greeting detection patterns
GREETING_PATTERNS = [
    r'\b(hi|hello|hey|howdy|hola|namaste|namaskar|vanakkam|namaskaram|namaskara)\b',
    r'\b(how are you|how r u|whats up|what\'s up|sup|good morning|good evening|good afternoon)\b',
    r'\b(jai hind|jai kisan|ram ram|radhe radhe|sat sri akal)\b',
    r'^(hi+|hey+|hello+|yo+)$',
]

def detect_greeting(text: str) -> bool:
    """Detect if text is a greeting."""
    if not text:
        return False
    t = text.lower().strip()
    if len(t) < 30:
        for p in GREETING_PATTERNS:
            if re.search(p, t, re.IGNORECASE):
                return True
    return False


INTENT_CLASSIFICATION_PROMPT = """You are an agricultural intent classifier for Indian farmers.
Given a farmer's query, classify it into EXACTLY ONE of these categories and extract entities.

Categories:
- crop_diagnosis: Disease/pest issues on crops
- pest_identification: Identifying insects/pests
- weather_query: Weather-related questions
- market_price: Mandi prices, selling decisions
- scheme_query: Government schemes, subsidies
- fertilizer_advice: Fertilizer/nutrient recommendations
- irrigation_advice: Water/irrigation questions
- seed_recommendation: Which seeds/varieties to plant
- crop_calendar: When to plant/harvest schedule
- yield_prediction: Expected yield questions
- sell_timing: When to sell crops
- general_advisory: General farming advice
- soil_analysis: Soil health questions
- crop_comparison: Comparing two crops
- emergency: Urgent crisis (flood, outbreak, severe damage)
- loan_readiness: Credit/loan questions
- insurance_claim: Crop insurance claims
- export_check: Export readiness questions
- rotation_plan: Crop rotation planning
- farm_diary_entry: Logging farm activities
- carbon_footprint: Environmental impact
- succession_plan: Farm succession planning

Respond in this exact JSON format:
{
    "query_type": "<category>",
    "confidence": <0.0-1.0>,
    "crop_mentioned": "<crop name or null>",
    "pest_mentioned": "<pest name or null>",
    "district": "<district or null>",
    "state": "<state or null>",
    "requires_weather": <true/false>,
    "requires_market": <true/false>,
    "requires_scheme": <true/false>,
    "requires_compliance": <true/false>,
    "summary": "<one line summary of what farmer needs>"
}"""

LANGUAGE_DETECTION_PROMPT = """Detect the language of this text and provide the ISO code.
Only return one of: en, hi, te, ta, kn
If mixed language, return the dominant one.
Respond with just the language code, nothing else."""


class InputProcessorAgent:
    """
    First agent in the pipeline. Normalizes all inputs into a structured query.
    Handles: text, voice (pre-transcribed), images, language detection, intent classification.
    """

    async def process(self, query: QueryInput) -> tuple[ProcessedQuery, AgentDecision]:
        """Process raw input into structured query with intent and entities."""
        start_time = time.time()
        decision = AgentDecision(agent_name=AgentName.INPUT_PROCESSOR)

        try:
            # Step 1: Get text from input (voice already transcribed by frontend)
            raw_text = ""
            if query.voice:
                raw_text = query.voice.text
                decision.tool_calls.append({"tool": "voice_transcription", "source": "frontend_web_speech_api"})
            elif query.text:
                raw_text = query.text

            if not raw_text and not query.images:
                raise ValueError("No text, voice, or image input provided")

            # Step 2: Detect language
            detected_language = query.language
            if raw_text and query.language == Language.ENGLISH:
                detected_language = await self._detect_language(raw_text)

            # Step 3: Translate to English for processing if needed
            normalized_text = raw_text
            if detected_language != Language.ENGLISH and raw_text:
                normalized_text = await self._translate_to_english(raw_text, detected_language)

            # If only image, add description
            if not raw_text and query.images:
                normalized_text = "Analyze this crop image for diseases or pests"

            # Step 4: Classify intent and extract entities
            classification = await self._classify_intent(normalized_text, bool(query.images))

            # Step 5: Build ProcessedQuery
            processed = ProcessedQuery(
                id=query.id,
                original_text=raw_text,
                normalized_text=normalized_text,
                detected_language=detected_language,
                query_type=QueryType(classification.get("query_type", "general_advisory")),
                intent_confidence=classification.get("confidence", 0.5),
                entities=classification,
                crop_mentioned=classification.get("crop_mentioned"),
                pest_mentioned=classification.get("pest_mentioned"),
                location=Location(
                    latitude=query.latitude,
                    longitude=query.longitude,
                    district=classification.get("district"),
                    state=classification.get("state"),
                ),
                has_image=len(query.images) > 0,
                image_data=query.images[0].base64_data if query.images else None,
                requires_weather=classification.get("requires_weather", False),
                requires_market=classification.get("requires_market", False),
                requires_scheme=classification.get("requires_scheme", False),
                requires_compliance=classification.get("requires_compliance", True),
            )

            # Auto-detect requirements based on query type
            if processed.query_type in [QueryType.CROP_DIAGNOSIS, QueryType.PEST_IDENTIFICATION]:
                processed.requires_compliance = True
                processed.requires_weather = True  # For spray timing
            if processed.query_type in [QueryType.SELL_TIMING, QueryType.MARKET_PRICE]:
                processed.requires_market = True
            if processed.query_type == QueryType.EMERGENCY:
                processed.requires_weather = True
                processed.requires_market = True
                processed.requires_scheme = True

            latency = (time.time() - start_time) * 1000
            decision.output_summary = f"Classified as {processed.query_type} with confidence {processed.intent_confidence:.2f}"
            decision.confidence = processed.intent_confidence
            decision.latency_ms = latency
            decision.input_summary = raw_text[:200]

            return processed, decision

        except Exception as e:
            latency = (time.time() - start_time) * 1000
            decision.error = str(e)
            decision.latency_ms = latency

            # Return a basic processed query even on error
            fallback = ProcessedQuery(
                id=query.id,
                original_text=query.text or "",
                normalized_text=query.text or "Help me with farming advice",
                detected_language=query.language,
                query_type=QueryType.GENERAL_ADVISORY,
                intent_confidence=0.3,
            )
            return fallback, decision

    async def _detect_language(self, text: str) -> Language:
        """Detect language of input text."""
        # Quick heuristic first (avoid API call for obvious cases)
        if self._is_likely_english(text):
            return Language.ENGLISH

        # Telugu unicode range check
        if any('\u0C00' <= c <= '\u0C7F' for c in text):
            return Language.TELUGU
        # Hindi/Devanagari
        if any('\u0900' <= c <= '\u097F' for c in text):
            return Language.HINDI
        # Tamil
        if any('\u0B80' <= c <= '\u0BFF' for c in text):
            return Language.TAMIL
        # Kannada
        if any('\u0C80' <= c <= '\u0CFF' for c in text):
            return Language.KANNADA

        # Fall back to LLM detection for romanized text
        try:
            result = await llm_router.complete(
                messages=[{"role": "user", "content": f"Detect language: {text[:200]}"}],
                system_prompt=LANGUAGE_DETECTION_PROMPT,
                
                max_tokens=10,
                temperature=0.1,
            )
            lang_code = result["content"].strip().lower()[:2]
            lang_map = {"en": Language.ENGLISH, "hi": Language.HINDI, "te": Language.TELUGU,
                       "ta": Language.TAMIL, "kn": Language.KANNADA}
            return lang_map.get(lang_code, Language.ENGLISH)
        except Exception:
            return Language.ENGLISH

    async def _translate_to_english(self, text: str, source_lang: Language) -> str:
        """Translate non-English text to English for processing."""
        try:
            lang_names = {Language.HINDI: "Hindi", Language.TELUGU: "Telugu",
                         Language.TAMIL: "Tamil", Language.KANNADA: "Kannada"}
            lang_name = lang_names.get(source_lang, "the local language")

            result = await llm_router.complete(
                messages=[{"role": "user", "content": f"Translate this {lang_name} text to English. Only output the translation, nothing else:\n\n{text}"}],
                
                max_tokens=500,
                temperature=0.1,
            )
            return result["content"].strip()
        except Exception:
            return text  # Return original if translation fails

    async def _classify_intent(self, text: str, has_image: bool) -> Dict[str, Any]:
        """Classify intent and extract entities using LLM."""
        query_text = text
        if has_image:
            query_text += " [User has also uploaded a crop image for analysis]"

        try:
            result = await llm_router.complete(
                messages=[{"role": "user", "content": f"Classify this farmer query:\n\n{query_text}"}],
                system_prompt=INTENT_CLASSIFICATION_PROMPT,
                
                json_mode=False,
                max_tokens=300,
                temperature=0.1,
            )

            import json
            content = result["content"].strip()
            # Handle potential markdown code blocks
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            classification = json.loads(content)
            classification["model_used"] = result.get("model", "")
            classification["provider_used"] = result.get("provider", "")
            return classification

        except Exception as e:
            # Fallback: keyword-based classification
            return self._keyword_classify(text, has_image)

    def _keyword_classify(self, text: str, has_image: bool) -> Dict[str, Any]:
        """Fallback keyword-based intent classification."""
        text_lower = text.lower()

        crop_keywords = [
            "cotton", "paddy", "rice", "wheat", "maize", "corn", "chilli", "tomato",
            "soybean", "groundnut", "mustard", "tur", "arhar", "gram", "lentil", "onion",
            "sugarcane", "millet", "jowar", "bajra", "ragi",
        ]
        crop_mentioned = next((crop for crop in crop_keywords if crop in text_lower), None)

        keywords = {
            QueryType.CROP_DIAGNOSIS: ["disease", "spots", "yellow", "wilting", "dying", "damaged", "brown", "rot", "blight", "fungus"],
            QueryType.PEST_IDENTIFICATION: ["pest", "insect", "worm", "bug", "caterpillar", "aphid", "whitefly", "mite", "bollworm"],
            QueryType.WEATHER_QUERY: ["weather", "rain", "temperature", "forecast", "monsoon", "drought", "frost"],
            QueryType.MARKET_PRICE: ["price", "mandi", "rate", "market", "sell", "selling"],
            QueryType.SCHEME_QUERY: ["scheme", "subsidy", "pm kisan", "government", "insurance", "pmfby"],
            QueryType.FERTILIZER_ADVICE: ["fertilizer", "urea", "dap", "nutrient", "npk", "manure"],
            QueryType.IRRIGATION_ADVICE: ["water", "irrigation", "drip", "sprinkler", "watering"],
            QueryType.SEED_RECOMMENDATION: ["seed", "variety", "which crop", "what to plant", "sowing"],
            QueryType.SELL_TIMING: ["when to sell", "hold", "best time to sell", "price going up"],
            QueryType.EMERGENCY: ["emergency", "flood", "drought", "outbreak", "severe", "urgent", "help"],
        }

        best_match = QueryType.GENERAL_ADVISORY
        best_score = 0

        for qtype, kws in keywords.items():
            score = sum(1 for kw in kws if kw in text_lower)
            if score > best_score:
                best_score = score
                best_match = qtype

        if has_image and best_match == QueryType.GENERAL_ADVISORY:
            best_match = QueryType.CROP_DIAGNOSIS

        return {
            "query_type": best_match.value,
            "confidence": min(0.3 + best_score * 0.15, 0.85),
            "crop_mentioned": crop_mentioned,
            "pest_mentioned": None,
            "requires_weather": best_match in [QueryType.CROP_DIAGNOSIS, QueryType.WEATHER_QUERY, QueryType.IRRIGATION_ADVICE, QueryType.EMERGENCY],
            "requires_market": best_match in [QueryType.MARKET_PRICE, QueryType.SELL_TIMING],
            "requires_scheme": best_match in [QueryType.SCHEME_QUERY],
            "requires_compliance": best_match in [QueryType.CROP_DIAGNOSIS, QueryType.PEST_IDENTIFICATION, QueryType.FERTILIZER_ADVICE],
            "summary": text[:100],
            "classification_method": "keyword_fallback",
        }

    def _is_likely_english(self, text: str) -> bool:
        """Quick check if text is likely English."""
        ascii_chars = sum(1 for c in text if c.isascii())
        return ascii_chars / max(len(text), 1) > 0.9


# Singleton
input_processor = InputProcessorAgent()
