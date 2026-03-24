"""
KrishiMitra Weather Analyzer Agent
Interprets weather data for agricultural decision-making.
Features: Spray windows, frost/heat alerts, drought risk, monsoon tracking, irrigation scheduling.
"""
import time
from typing import Tuple, Optional
from models.schemas import (
    WeatherAnalysis, ProcessedQuery, AgentDecision, AgentName, Location
)
from tools.weather import weather_tool
from providers.router import llm_router
from config import LLMProvider


class WeatherAnalyzerAgent:
    """Analyzes weather data and generates agricultural weather advisories."""

    async def analyze(
        self,
        query: ProcessedQuery,
        location_override: Optional[Location] = None,
    ) -> Tuple[WeatherAnalysis, AgentDecision]:
        """Get weather analysis with agricultural interpretation."""
        start_time = time.time()
        decision = AgentDecision(agent_name=AgentName.WEATHER_ANALYZER)

        try:
            # Determine location
            location = location_override or query.location or Location(
                latitude=17.385, longitude=78.4867,
                district="Hyderabad", state="Telangana"
            )

            # Fetch weather data
            weather = await weather_tool.get_forecast(location)

            decision.tool_calls.append({
                "tool": "open_meteo_api",
                "location": f"{location.latitude},{location.longitude}",
                "data_freshness": weather.data_freshness,
            })

            # If query is specifically about weather, enhance with LLM interpretation
            if query.query_type.value in ["weather_query", "irrigation_advice"]:
                enhanced_advisory = await self._enhance_advisory(
                    weather, query.normalized_text, query.crop_mentioned
                )
                if enhanced_advisory:
                    weather.agricultural_advisory = enhanced_advisory

            # Add crop-specific advice if crop is mentioned
            if query.crop_mentioned:
                crop_advice = self._get_crop_specific_weather_advice(
                    weather, query.crop_mentioned
                )
                if crop_advice:
                    weather.agricultural_advisory += " " + crop_advice

            decision.confidence = 0.9 if weather.data_freshness == "live" else 0.6 if weather.data_freshness == "cached" else 0.3
            decision.latency_ms = (time.time() - start_time) * 1000
            decision.output_summary = (
                f"Weather: {weather.data_freshness} data. "
                f"Spray window: {'Yes' if weather.spray_window and weather.spray_window.get('suitable') else 'No'}. "
                f"Alerts: {'Frost' if weather.frost_risk else ''} {'HeatWave' if weather.heat_wave_risk else ''} {'Drought' if weather.drought_risk else 'None'}"
            )
            decision.guardrails_checked = ["data_freshness_validation"]
            if weather.data_freshness in ["stale", "unavailable"]:
                decision.guardrails_triggered = ["stale_data_warning"]
                decision.fallback_used = True
                decision.fallback_reason = "Weather data not fresh - using cached/fallback"

            return weather, decision

        except Exception as e:
            decision.error = str(e)
            decision.latency_ms = (time.time() - start_time) * 1000
            fallback = WeatherAnalysis(
                agricultural_advisory="Weather data temporarily unavailable. Please check local conditions before any spraying or field operations.",
                data_freshness="unavailable",
                sources=["Fallback - weather service error"],
            )
            return fallback, decision

    async def _enhance_advisory(
        self, weather: WeatherAnalysis, query_text: str, crop: Optional[str]
    ) -> Optional[str]:
        """Use LLM to generate enhanced weather advisory for specific query."""
        try:
            weather_summary = (
                f"Current: {weather.current_conditions.get('description', 'N/A')}, "
                f"Temp: {weather.current_conditions.get('temperature', 'N/A')}°C, "
                f"Humidity: {weather.current_conditions.get('humidity', 'N/A')}%, "
                f"Soil moisture: {weather.current_conditions.get('soil_moisture', 'N/A')}\n"
                f"Spray window: {weather.spray_window}\n"
                f"Frost risk: {weather.frost_risk}, Heat wave: {weather.heat_wave_risk}, Drought: {weather.drought_risk}\n"
                f"7-day rainfall total: {sum(d.rainfall_mm or 0 for d in weather.forecast_7day):.0f}mm"
            )

            prompt = (
                f"Farmer's question: {query_text}\n\n"
                f"Weather data:\n{weather_summary}\n\n"
                f"{'Crop: ' + crop if crop else ''}\n\n"
                f"Give a concise, actionable agricultural weather advisory in 3-4 sentences. "
                f"Focus on what the farmer should DO based on this weather. Be specific about timing."
            )

            result = await llm_router.complete(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You are an agricultural weather advisor for Indian farmers. Give practical, specific advice.",
                
                max_tokens=300,
                temperature=0.3,
            )
            return result["content"].strip()
        except Exception:
            return None

    def _get_crop_specific_weather_advice(
        self, weather: WeatherAnalysis, crop: str
    ) -> str:
        """Get crop-specific weather advice."""
        crop_lower = crop.lower()
        advice_parts = []

        # Temperature thresholds by crop
        crop_temp_thresholds = {
            "paddy": {"min_safe": 15, "max_safe": 38, "optimal_min": 22, "optimal_max": 32},
            "cotton": {"min_safe": 15, "max_safe": 42, "optimal_min": 21, "optimal_max": 35},
            "wheat": {"min_safe": 5, "max_safe": 30, "optimal_min": 12, "optimal_max": 25},
            "chilli": {"min_safe": 15, "max_safe": 40, "optimal_min": 20, "optimal_max": 30},
            "tomato": {"min_safe": 10, "max_safe": 35, "optimal_min": 18, "optimal_max": 27},
            "maize": {"min_safe": 10, "max_safe": 40, "optimal_min": 20, "optimal_max": 33},
            "groundnut": {"min_safe": 15, "max_safe": 40, "optimal_min": 25, "optimal_max": 35},
            "soybean": {"min_safe": 10, "max_safe": 38, "optimal_min": 20, "optimal_max": 30},
        }

        thresholds = crop_temp_thresholds.get(crop_lower)
        if thresholds and weather.forecast_7day:
            for day in weather.forecast_7day[:3]:
                if day.temperature_max and day.temperature_max > thresholds["max_safe"]:
                    advice_parts.append(
                        f"Temperature on {day.forecast_date} ({day.temperature_max}°C) exceeds safe limit for {crop} ({thresholds['max_safe']}°C). "
                        f"Consider shade nets or increased irrigation."
                    )
                    break
                if day.temperature_min and day.temperature_min < thresholds["min_safe"]:
                    advice_parts.append(
                        f"Temperature on {day.forecast_date} ({day.temperature_min}°C) is below safe limit for {crop} ({thresholds['min_safe']}°C). "
                        f"Protect with mulching or covering."
                    )
                    break

        # Water requirements
        crop_water_needs = {
            "paddy": "high (standing water needed)",
            "cotton": "moderate (450-650mm total)",
            "wheat": "moderate (300-500mm total)",
            "chilli": "moderate (avoid waterlogging)",
            "tomato": "moderate (consistent moisture, no waterlogging)",
        }

        if crop_lower in crop_water_needs and weather.drought_risk:
            advice_parts.append(
                f"{crop.title()} needs {crop_water_needs[crop_lower]} water. "
                f"With drought risk, plan irrigation carefully."
            )

        return " ".join(advice_parts)


# Singleton
weather_analyzer = WeatherAnalyzerAgent()
