"""
KrishiMitra Advisory Generator Agent
Synthesizes outputs from all specialist agents into a coherent, actionable
advisory in the farmer's preferred language.
"""
import time
import json
from typing import Tuple, Optional, Dict, Any, List
from models.schemas import (
    Advisory, AdvisorySection, ProcessedQuery, AgentDecision, AgentName,
    CropDiagnosis, WeatherAnalysis, MarketAnalysis, SchemeAnalysis, SoilAnalysis,
    YieldPrediction, ComplianceCheck, Language, ConfidenceLevel, ComplianceStatus
)
from providers.router import llm_router
from config import LLMProvider, SUPPORTED_LANGUAGES


SYNTHESIS_PROMPT = """You are KrishiMitra, an AI agricultural advisor for Indian farmers.
Synthesize the following specialist agent outputs into a clear, actionable advisory.

CRITICAL RULES FOR CROP PLANTING/RECOMMENDATION QUERIES:
If the farmer asks what to plant, or if they can plant a specific crop like Cotton (e.g., "Can I plant cotton?"), you MUST act as an expert District Agriculture Officer and structure your response as follows:
1. Personalized Greeting: Greet the farmer warmly (e.g. "Hello Kisan Bhai!").
2. Location Analysis: Is this crop famous/suitable in their district?
3. Government Suggestions: What the government officially recommends for this agro-climatic zone.
4. Crop Economics (1 Acre Estimate):
   - Timeline & Harvesting: Exact number of days to completely grow the crop if planted today.
   - Estimated Cost: Approximate cost of cultivation (seeds, fertilizer, labor).
   - Estimated Yield: Expected yield in quintals.
   - Expected Income: Calculate (Estimated Yield * Current Market Price).
   - Net Profit: (Expected Income - Estimated Cost).
5. Selling Strategy: Where exactly to sell the harvest eventually (use the Market data for nearby mandis).
6. Alternatives & Possibilities: Provide 2 high-profit alternative crops they could consider.
*Note: If they are asking about PLANTING, ignore any "SELL NOW" advice from the Market Agent. Use the market price strictly for calculating Expected Income.*

GENERAL RULES:
1. Use simple language a farmer with basic education can understand.
2. Be specific with quantities, timing, and actions.
3. Start with the most urgent/important advice.
4. Include confidence level for each recommendation.
5. Always mention when to consult a local expert.

Respond in this JSON format:
{
    "summary": "<2-3 sentence summary of key advice>",
    "sections": [
        {
            "title": "<section title>",
            "content": "<detailed content with specific actions>",
            "confidence": "<high/medium/low>",
            "sources": ["<data source>"]
        }
    ],
    "immediate_actions": ["<action 1>", "<action 2>"],
    "warnings": ["<any important warnings>"],
    "follow_up": "<when to check back or take next action>"
}"""

SYNTHESIS_PROMPT_LOCALIZED = """You are KrishiMitra, an AI agricultural advisor for Indian farmers.
Synthesize the following specialist agent outputs into a clear, actionable advisory.

CRITICAL: You MUST respond ENTIRELY in {language_name}. Every single word of your response must be in {language_name}.
Use agricultural terms that farmers in {region} would understand.

CRITICAL RULES FOR CROP PLANTING/RECOMMENDATION QUERIES:
If the farmer asks what to plant, or if they can plant a specific crop, act as an expert District Agriculture Officer. You MUST structure your response as follows (in {language_name}):
1. Personalized Greeting: Greet them warmly in {language_name} (e.g. "నమస్కారం రైతు సోదరా", "नमस्ते किसान भाई").
2. Location Analysis: Is this crop famous/suitable in their district based on data?
3. Government Suggestions: What the government officially recommends here.
4. Crop Economics (1 Acre Estimate):
   - Timeline & Harvesting: Exact number of days to fully grow the crop if sown today.
   - Estimated Cost: Approximate cost of cultivation (seeds, fertilizer, labor).
   - Estimated Yield: Expected yield in quintals.
   - Expected Income: Calculate (Estimated Yield * Current Market Price).
   - Net Profit: (Expected Income - Estimated Cost).
5. Selling Strategy: Where exactly to sell the harvest (nearest good mandis based on Market data).
6. Alternatives: Provide 2 high-profit alternative crops.
*Note: If asking about PLANTING, ignore "SELL NOW" triggers from Market info. Use prices strictly to show future profitability.*

GENERAL RULES:
1. Use simple {language_name}.
2. Be specific with quantities and timing.
3. Always mention consulting a local Krishi Vigyan Kendra (KVK).

Respond in EXACTLY this JSON format (but ALL text content MUST be in {language_name}):
{{
    "summary": "<2-3 sentence summary in {language_name}>",
    "sections": [
        {{
            "title": "<section title in {language_name}>",
            "content": "<detailed content in {language_name}>",
            "confidence": "<high/medium/low>",
            "sources": ["<data source>"]
        }}
    ],
    "immediate_actions": ["<action in {language_name}>"],
    "warnings": ["<warning in {language_name}>"],
    "follow_up": "<follow up advice in {language_name}>"
}}"""

TRANSLATION_PROMPT = """Translate the following agricultural advisory from English to {language}.
Keep it natural and conversational - as if a knowledgeable farmer friend is giving advice.
Use common agricultural terms that farmers in {region} would understand.
Do NOT use overly formal or bookish language.
Maintain all specific numbers, quantities, and technical product names in their original form.

Respond with ONLY the translated text, nothing else."""


class AdvisoryGeneratorAgent:
    """Synthesizes all agent outputs into farmer-friendly advisory."""

    async def generate(
        self,
        query: ProcessedQuery,
        diagnosis: Optional[CropDiagnosis] = None,
        weather: Optional[WeatherAnalysis] = None,
        market: Optional[MarketAnalysis] = None,
        schemes: Optional[SchemeAnalysis] = None,
        soil: Optional[SoilAnalysis] = None,
        yield_prediction: Optional[YieldPrediction] = None,
        research_docs: Optional[List[Dict]] = None,
        compliance: Optional[ComplianceCheck] = None,
        geo_data: Optional[Dict] = None,
    ) -> Tuple[Advisory, AgentDecision]:
        """Generate complete advisory from all agent outputs."""
        start_time = time.time()
        decision = AgentDecision(agent_name=AgentName.ADVISORY_GENERATOR)

        try:
            # Build context from all agents
            context = self._build_context_variables(
                query, diagnosis, weather, market, schemes, 
                soil, yield_prediction, research_docs, compliance, geo_data
            )

            # Choose prompt based on language — generate DIRECTLY in target language
            lang_configs = {
                Language.HINDI: ("Hindi", "North India"),
                Language.TELUGU: ("Telugu", "Telangana/Andhra Pradesh"),
                Language.TAMIL: ("Tamil", "Tamil Nadu"),
                Language.KANNADA: ("Kannada", "Karnataka"),
            }

            if query.detected_language in lang_configs:
                lang_name, region = lang_configs[query.detected_language]
                active_prompt = SYNTHESIS_PROMPT_LOCALIZED.format(language_name=lang_name, region=region)
            else:
                active_prompt = SYNTHESIS_PROMPT

            # Generate synthesis using LLM
            # NOTE: Don't use json_mode=False — Groq llama-3.3-70b doesn't reliably produce JSON with response_format
            # Instead, we instruct JSON in the prompt and parse it ourselves
            result = await llm_router.complete(
                messages=[{"role": "user", "content": f"Generate advisory for this farmer query:\n\nQuery: {query.original_text}\n\nAgent outputs:\n{json.dumps(context, default=str, indent=2)}"}],
                system_prompt=active_prompt,
                json_mode=False,
                max_tokens=2000,
                temperature=0.3,
            )

            decision.model_used = result.get("model", "")
            decision.provider_used = result.get("provider", "")
            decision.tokens_used = result.get("tokens", 0)

            # Parse synthesis
            content = result["content"].strip()
            if "```" in content:
                content = content.split("```")[1]
                # Clean common LLM response artifacts
                if content.startswith("json"):
                    content = content[4:]
                # Strip markdown code fences
                if content.startswith("```json"):
                    content = content[7:]
                if content.startswith("```"):
                    content = content[3:]
                if content.endswith("```"):
                    content = content[:-3]
                content = content.strip()

            try:
                synthesis = json.loads(content)
            except json.JSONDecodeError:
                # Try to find JSON object in the response
                import re
                json_match = re.search(r'\{[\s\S]*\}', content)
                if json_match:
                    try:
                        synthesis = json.loads(json_match.group())
                    except Exception:
                        # Second pass: remove common trailing commas before } or ]
                        cleaned = re.sub(r",\s*([}\]])", r"\1", json_match.group())
                        try:
                            synthesis = json.loads(cleaned)
                        except Exception:
                            synthesis = {"summary": content[:500], "sections": [], "immediate_actions": [], "warnings": []}
                else:
                    synthesis = {"summary": content[:500], "sections": [], "immediate_actions": [], "warnings": []}

            # Build Advisory object
            sections = []
            for s in synthesis.get("sections", []):
                sections.append(AdvisorySection(
                    title=s.get("title", "Advisory"),
                    content=s.get("content", ""),
                    confidence=ConfidenceLevel(s.get("confidence", "medium")),
                    sources=s.get("sources", []),
                ))

            # Add compliance warnings as a section if any
            if compliance and compliance.status != ComplianceStatus.APPROVED:
                compliance_content = self._format_compliance_warnings(compliance)
                sections.append(AdvisorySection(
                    title="Safety & Compliance Notes",
                    content=compliance_content,
                    confidence=ConfidenceLevel.HIGH,
                    sources=["CIB&RC Pesticide Database", "Organic Certification Standards"],
                ))

            advisory = Advisory(
                query_id=query.id,
                language=query.detected_language,
                summary=synthesis.get("summary", ""),
                sections=sections,
                crop_diagnosis=diagnosis,
                weather_analysis=weather,
                market_analysis=market,
                scheme_analysis=schemes,
                compliance_check=compliance,
                overall_confidence=self._calculate_overall_confidence(diagnosis, weather, market),
                agents_used=self._get_agents_used(diagnosis, weather, market, schemes, compliance),
            )

            # Translate if needed — only if direct generation didn't produce target language
            # Check if summary contains non-ASCII (likely already in target language)
            if query.detected_language != Language.ENGLISH:
                summary_text = advisory.summary or ""
                has_non_ascii = any(ord(c) > 127 for c in summary_text[:100])
                if not has_non_ascii:
                    # Response is still in English, needs translation
                    advisory = await self._translate_advisory(advisory, query.detected_language)

            advisory.generation_time_ms = (time.time() - start_time) * 1000

            decision.confidence = 0.85
            decision.latency_ms = advisory.generation_time_ms
            decision.output_summary = f"Generated {len(sections)}-section advisory in {query.detected_language.value}"

            return advisory, decision

        except Exception as e:
            decision.error = str(e)
            decision.latency_ms = (time.time() - start_time) * 1000

            # Smart fallback: construct useful response from raw agent data
            fallback_summary_parts = []
            
            if weather and hasattr(weather, 'temperature'):
                fallback_summary_parts.append(f"Current weather: {weather.temperature}°C, {weather.condition}.")
                if hasattr(weather, 'spray_window') and weather.spray_window:
                    fallback_summary_parts.append(f"Spray window: {weather.spray_window}.")
            
            if market and hasattr(market, 'best_mandi'):
                bm = market.best_mandi
                if bm:
                    price = bm.get('price_per_quintal', bm.get('price', 'N/A')) if isinstance(bm, dict) else getattr(bm, 'price_per_quintal', 'N/A')
                    fallback_summary_parts.append(f"Best market price: ₹{price}/quintal.")
            
            if diagnosis and hasattr(diagnosis, 'disease_name') and diagnosis.disease_name:
                fallback_summary_parts.append(f"Detected issue: {diagnosis.disease_name}.")
            
            if schemes:
                fallback_summary_parts.append("Government schemes are available for your eligibility.")

            if soil and soil.data:
                fallback_summary_parts.append(f"Soil pH: {soil.data.ph_water}, Organic Carbon: {soil.data.organic_carbon_g_kg} g/kg.")
            
            if not fallback_summary_parts:
                fallback_summary_parts.append("I found some data but couldn't generate a detailed advisory.")
            
            # Translate fallback to farmer's language
            fallback_translations = {
                "hi": {
                    "I found some data but couldn't generate a detailed advisory.": "मुझे कुछ डेटा मिला लेकिन विस्तृत सलाह नहीं बना पाया।",
                    "Best market price:": "सबसे अच्छा बाजार भाव:",
                    "Government schemes are available for your eligibility.": "आपकी पात्रता के लिए सरकारी योजनाएं उपलब्ध हैं।",
                    "Soil pH:": "मिट्टी का पीएच:",
                    "Organic Carbon:": "जैविक कार्बन:",
                },
                "te": {
                    "I found some data but couldn't generate a detailed advisory.": "నాకు కొంత డేటా దొరికింది కానీ వివరమైన సలహా ఇవ్వలేకపోయాను.",
                    "Best market price:": "ఉత్తమ మార్కెట్ ధర:",
                    "Government schemes are available for your eligibility.": "మీ అర్హతకు ప్రభుత్వ పథకాలు అందుబాటులో ఉన్నాయి.",
                    "Soil pH:": "నేల pH:",
                    "Organic Carbon:": "సేంద్రీయ కార్బన్:",
                },
                "ta": {
                    "I found some data but couldn't generate a detailed advisory.": "சில தரவுகள் கிடைத்தன ஆனால் விரிவான ஆலோசனை உருவாக்க முடியவில்லை.",
                    "Best market price:": "சிறந்த சந்தை விலை:",
                    "Government schemes are available for your eligibility.": "உங்கள் தகுதிக்கு அரசு திட்டங்கள் உள்ளன.",
                    "Soil pH:": "மண் pH:",
                    "Organic Carbon:": "கரிம கார்பன்:",
                },
                "kn": {
                    "I found some data but couldn't generate a detailed advisory.": "ಕೆಲವು ಡೇಟಾ ಸಿಕ್ಕಿತು ಆದರೆ ವಿವರವಾದ ಸಲಹೆ ನೀಡಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.",
                    "Best market price:": "ಅತ್ಯುತ್ತಮ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ:",
                    "Government schemes are available for your eligibility.": "ನಿಮ್ಮ ಅರ್ಹತೆಗೆ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು ಲಭ್ಯವಿದೆ.",
                    "Soil pH:": "ಮಣ್ಣಿನ pH:",
                    "Organic Carbon:": "ಸಾವಯವ ಇಂಗಾಲ:",
                },
            }
            lang_key = query.detected_language.value if hasattr(query.detected_language, 'value') else str(query.detected_language)
            if lang_key in fallback_translations:
                translated_parts = []
                for part in fallback_summary_parts:
                    translated = part
                    for en_text, local_text in fallback_translations[lang_key].items():
                        translated = translated.replace(en_text, local_text)
                    translated_parts.append(translated)
                fallback_summary_parts = translated_parts
            
            fallback_summary = " ".join(fallback_summary_parts)

            fallback = Advisory(
                query_id=query.id,
                language=query.detected_language,
                summary=fallback_summary,
                sections=self._build_fallback_sections(diagnosis, weather, market, schemes, soil),
                crop_diagnosis=diagnosis,
                weather_analysis=weather,
                market_analysis=market,
                scheme_analysis=schemes,
                compliance_check=compliance,
                overall_confidence=ConfidenceLevel.LOW,
                disclaimer="Advisory generation encountered an error. Please consult local agricultural officer for detailed guidance.",
            )
            return fallback, decision

    def _build_context_variables(
        self, query, diagnosis, weather, market, schemes, soil, yield_prediction, research_docs, compliance, geo_data
    ) -> Dict:
        """Build context dictionary from all agent outputs."""
        ctx = {"farmer_query": query.normalized_text, "crop": query.crop_mentioned}

        if diagnosis:
            ctx["diagnosis"] = {
                "disease": diagnosis.disease_name,
                "pest": diagnosis.pest_name,
                "confidence": diagnosis.confidence,
                "severity": diagnosis.severity,
                "symptoms": diagnosis.symptoms_matched[:5],
                "treatments": [
                    t if isinstance(t, dict) else {"name": str(t)}
                    for t in diagnosis.treatments[:3]
                ],
                "organic_options": [
                    t if isinstance(t, dict) else {"name": str(t)}
                    for t in diagnosis.organic_treatments[:3]
                ],
                "prevention": diagnosis.prevention_measures[:3],
            }

        if weather:
            ctx["weather"] = {
                "conditions": weather.current_conditions,
                "spray_window": weather.spray_window,
                "frost_risk": weather.frost_risk,
                "heat_wave": weather.heat_wave_risk,
                "drought_risk": weather.drought_risk,
                "advisory": weather.agricultural_advisory,
                "data_freshness": weather.data_freshness,
            }

        if market:
            ctx["market"] = {
                "commodity": market.commodity,
                "best_mandi": {
                    "name": market.best_mandi.mandi_name if market.best_mandi else None,
                    "price": market.best_mandi.modal_price if market.best_mandi else None,
                    "distance": market.best_mandi.distance_km if market.best_mandi else None,
                },
                "msp": market.msp_rate,
                "trend_7d": market.price_trend_7d,
                "recommendation": market.sell_recommendation,
                "reasoning": market.sell_reasoning,
            }

        if schemes:
            ctx["schemes"] = {
                "matched": [
                    {"name": s.scheme_name, "benefit": s.benefit, "status": s.eligibility_status}
                    for s in schemes.matched_schemes[:5]
                ],
                "total_benefit": schemes.total_potential_benefit,
            }

        if soil and soil.data:
            ctx["soil"] = f"pH: {soil.data.ph_water}, Organic Carbon: {soil.data.organic_carbon_g_kg} g/kg, " \
                        f"Sand: {soil.data.sand_percent}%, Clay: {soil.data.clay_percent}%\n" \
                        f"Analysis: {soil.general_recommendation}"
        else:
            ctx["soil"] = "No hyper-local soil data available for this location."
            
        if yield_prediction:
            ctx["ml_yield"] = f"{yield_prediction.expected_yield_quintals_per_acre} Quintals/Acre " \
                              f"(95% CI: [{yield_prediction.confidence_interval_low} - {yield_prediction.confidence_interval_high}]). " \
                              f"Source: {yield_prediction.model_version}"
        else:
            ctx["ml_yield"] = "No deterministic math model prediction ran."
            
        if research_docs:
            ctx["research"] = "\n".join([f"- {d['text']} (Source: {d['source']}, {d['year']})" for d in research_docs])
        else:
            ctx["research"] = "No scientific literature found."

        if compliance:
            ctx["compliance"] = {
                "status": compliance.status.value,
                "violations": len(compliance.violations),
                "warnings": len(compliance.warnings),
            }

        if geo_data:
            ctx["civic_context"] = f"Location: {geo_data['district']}, {geo_data['state']}\n" \
                                   f"Nearest Agri Office: {geo_data['nearest_office']} (Ph: {geo_data['contact']})\n" \
                                   f"Common Area Crops: {', '.join(geo_data['common_crops'])}\n" \
                                   f"Common Area Pests: {', '.join(geo_data['common_diseases'])}"
        else:
            ctx["civic_context"] = "Local geographic context unavailable."

        return ctx

    def _format_compliance_warnings(self, compliance: ComplianceCheck) -> str:
        """Format compliance warnings into readable text."""
        parts = []

        for v in compliance.violations:
            parts.append(f"⚠ BLOCKED: {v.get('message', 'Compliance violation detected')}")

        for w in compliance.warnings:
            parts.append(f"⚡ Warning: {w.get('message', 'Please exercise caution')}")

        for a in compliance.alternatives_suggested:
            parts.append(f"✅ Safe alternative: Use {a.get('use', 'approved input')} instead of {a.get('instead_of', 'blocked input')}")

        return "\n".join(parts)

    def _calculate_overall_confidence(self, diagnosis, weather, market) -> ConfidenceLevel:
        """Calculate overall advisory confidence."""
        scores = []
        if diagnosis:
            scores.append(diagnosis.confidence)
        if weather:
            scores.append(0.9 if weather.data_freshness == "live" else 0.5)
        if market:
            scores.append(0.8)

        if not scores:
            return ConfidenceLevel.LOW

        avg = sum(scores) / len(scores)
        if avg >= 0.7:
            return ConfidenceLevel.HIGH
        elif avg >= 0.4:
            return ConfidenceLevel.MEDIUM
        return ConfidenceLevel.LOW

    def _get_agents_used(self, diagnosis, weather, market, schemes, compliance) -> List[str]:
        """List which agents contributed to this advisory."""
        agents = ["input_processor", "orchestrator", "advisory_generator"]
        if diagnosis:
            agents.append("crop_diagnostician")
        if weather:
            agents.append("weather_analyzer")
        if market:
            agents.append("market_intelligence")
        if schemes:
            agents.append("scheme_advisor")
        if compliance:
            agents.append("compliance_guardian")
        agents.append("audit_logger")
        return agents

    async def _translate_advisory(self, advisory: Advisory, target_lang: Language) -> Advisory:
        """Translate advisory to farmer's language safely using JSON structure."""
        lang_names = {
            Language.HINDI: ("Hindi", "North India"),
            Language.TELUGU: ("Telugu", "Telangana/Andhra Pradesh"),
            Language.TAMIL: ("Tamil", "Tamil Nadu"),
            Language.KANNADA: ("Kannada", "Karnataka"),
        }

        lang_name, region = lang_names.get(target_lang, ("Hindi", "India"))

        try:
            payload_to_translate = {
                "summary": advisory.summary,
                "sections": [{"title": s.title, "content": s.content} for s in advisory.sections]
            }

            system_p = f"You are a translation engine. Translate all string values in the provided JSON from English to {lang_name} (using {region} dialect terminology). Keep the JSON keys in English. Return ONLY the translated JSON object."

            result = await llm_router.complete(
                messages=[{"role": "user", "content": json.dumps(payload_to_translate)}],
                system_prompt=system_p,
                json_mode=True,
                max_tokens=3000,
                temperature=0.1,
            )

            translated = json.loads(result["content"])

            if "summary" in translated and translated["summary"]:
                advisory.summary = translated["summary"]

            if "sections" in translated and isinstance(translated["sections"], list):
                for i, sec_data in enumerate(translated["sections"]):
                    if i < len(advisory.sections):
                        advisory.sections[i].title = sec_data.get("title", advisory.sections[i].title)
                        advisory.sections[i].content = sec_data.get("content", advisory.sections[i].content)

        except Exception as e:
            # Keep original if translation fails
            pass

        return advisory

    def _build_fallback_sections(self, diagnosis, weather, market, schemes, soil) -> List[AdvisorySection]:
        """Build sections from raw data when LLM synthesis fails."""
        sections = []

        if diagnosis and (diagnosis.disease_name or diagnosis.pest_name):
            treatments_text = "\n".join([
                f"- {t.get('name', t) if isinstance(t, dict) else t}: {t.get('dose', '') if isinstance(t, dict) else ''}"
                for t in diagnosis.treatments[:3]
            ])
            sections.append(AdvisorySection(
                title="Crop Health",
                content=f"Detected: {diagnosis.disease_name or diagnosis.pest_name} (Confidence: {diagnosis.confidence:.0%}). Treatments:\n{treatments_text}",
                confidence=ConfidenceLevel.MEDIUM,
            ))

        if weather:
            sections.append(AdvisorySection(
                title="Weather",
                content=weather.agricultural_advisory,
                confidence=ConfidenceLevel.HIGH if weather.data_freshness == "live" else ConfidenceLevel.LOW,
            ))

        if market and market.current_prices:
            sections.append(AdvisorySection(
                title="Market Prices",
                content=f"{market.commodity}: Best price at {market.best_mandi.mandi_name if market.best_mandi else 'N/A'} - INR {market.best_mandi.modal_price if market.best_mandi else 0}/quintal. Recommendation: {market.sell_recommendation}",
                confidence=ConfidenceLevel.MEDIUM,
            ))

        if schemes and schemes.matched_schemes:
            scheme_text = "\n".join([
                f"- {s.scheme_name}: {s.benefit}"
                for s in schemes.matched_schemes[:3]
            ])
            sections.append(AdvisorySection(
                title="Government Schemes",
                content=f"You may be eligible for:\n{scheme_text}",
                confidence=ConfidenceLevel.MEDIUM,
            ))
        
        if soil and soil.data:
            sections.append(AdvisorySection(
                title="Soil Analysis",
                content=f"pH: {soil.data.ph_water}, Organic Carbon: {soil.data.organic_carbon_g_kg} g/kg, "
                        f"Sand: {soil.data.sand_percent}%, Clay: {soil.data.clay_percent}%. "
                        f"General Recommendation: {soil.general_recommendation}",
                confidence=ConfidenceLevel.HIGH,
            ))

        return sections


# Singleton
advisory_generator = AdvisoryGeneratorAgent()
