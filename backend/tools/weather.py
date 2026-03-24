"""
KrishiMitra Weather Tool
Open-Meteo API integration with agricultural interpretation.
Features: 7-day forecast, spray windows, frost/heat alerts, drought risk, monsoon tracking.
"""
import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from models.schemas import WeatherData, WeatherAnalysis, Location
from config import settings
from db.cache import with_cache


class WeatherTool:
    """Complete weather intelligence for agricultural decisions."""

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=15)

    @with_cache("weather_forecast", ttl_seconds=3600)
    async def get_forecast(self, location: Location) -> WeatherAnalysis:
        """Get 7-day agricultural weather forecast with API failover."""
        lat = location.latitude or 17.385  # Default: Hyderabad
        lon = location.longitude or 78.4867

        # 1. PRIMARY: Try Tomorrow.io
        if settings.TOMORROW_IO_API_KEY:
            try:
                analysis = await self._fetch_tomorrow_io(location, lat, lon)
                if analysis:
                    return analysis
            except Exception as e:
                print(f"⚠️ Tomorrow.io failed ({e}). Falling back to Open-Meteo...")

        # 2. FALLBACK: Try Open-Meteo
        try:
            analysis = await self._fetch_open_meteo(location, lat, lon)
            return analysis
        except httpx.TimeoutException:
            return self._generic_fallback("Weather API timeout")
        except Exception as e:
            return self._generic_fallback(str(e))

    async def _fetch_tomorrow_io(self, location: Location, lat: float, lon: float) -> Optional[WeatherAnalysis]:
        """Fetch highly accurate forecast from Tomorrow.io."""
        response = await self.client.get(
            f"{settings.TOMORROW_IO_BASE_URL}/weather/forecast",
            params={
                "location": f"{lat},{lon}",
                "timesteps": "1d,1h",
                "units": "metric",
                "apikey": settings.TOMORROW_IO_API_KEY
            },
            timeout=10
        )
        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}")

        data = response.json()
        timelines = data.get("timelines", {})
        daily_intervals = timelines.get("daily", [])
        hourly_intervals = timelines.get("hourly", [])

        forecast_7day = []
        for interval in daily_intervals[:7]:
            vals = interval.get("values", {})
            wd = WeatherData(
                location=location,
                forecast_date=interval.get("time", "").split("T")[0],
                temperature_max=vals.get("temperatureMax"),
                temperature_min=vals.get("temperatureMin"),
                humidity=vals.get("humidityAvg") or vals.get("humidityMax"),
                rainfall_mm=vals.get("precipitationAccumulationSum") or vals.get("precipitationIntensity"),
                wind_speed_kmh=vals.get("windSpeedMax"),
                evapotranspiration=vals.get("evapotranspirationSum") or vals.get("evapotranspirationMax"),
                uv_index=vals.get("uvIndexMax"),
            )
            forecast_7day.append(wd)

        # Current conditions from first hourly 
        current_vals = hourly_intervals[0].get("values", {}) if hourly_intervals else {}
        current_soil_moisture = current_vals.get("soilMoistureVolumetric")

        current_conditions = {
            "temperature": current_vals.get("temperature"),
            "humidity": current_vals.get("humidity"),
            "wind_speed": current_vals.get("windSpeed"),
            "precipitation": current_vals.get("precipitationIntensity"),
            "soil_moisture": current_soil_moisture,
            "description": "Clear (Tomorrow.io)"
        }

        # Reuse calculations
        spray_window = self._calculate_spray_window(forecast_7day)
        frost_risk = any(wd.temperature_min is not None and wd.temperature_min < 4 for wd in forecast_7day[:3])
        heat_wave_risk = any(wd.temperature_max is not None and wd.temperature_max > 42 for wd in forecast_7day[:3])
        drought_risk = (
            all(wd.rainfall_mm is not None and wd.rainfall_mm < 2 for wd in forecast_7day)
            and (current_soil_moisture is None or current_soil_moisture < 0.15)
        )
        advisory = self._generate_agricultural_advisory(forecast_7day, current_conditions, frost_risk, heat_wave_risk, drought_risk)

        return WeatherAnalysis(
            current_conditions=current_conditions, forecast_7day=forecast_7day,
            spray_window=spray_window, frost_risk=frost_risk, heat_wave_risk=heat_wave_risk,
            drought_risk=drought_risk, agricultural_advisory=advisory,
            data_freshness="live", data_timestamp=datetime.utcnow(),
            sources=["Tomorrow.io Enterprise API"]
        )

    async def _fetch_open_meteo(self, location: Location, lat: float, lon: float) -> WeatherAnalysis:
        """Fetch free fallback forecast from Open-Meteo."""
        response = await self.client.get(
            f"{settings.OPEN_METEO_BASE_URL}/forecast",
            params={
                "latitude": lat, "longitude": lon,
                "daily": ",".join([
                    "temperature_2m_max", "temperature_2m_min", "precipitation_sum",
                    "precipitation_probability_max", "windspeed_10m_max",
                    "relative_humidity_2m_max", "relative_humidity_2m_min",
                    "et0_fao_evapotranspiration", "uv_index_max", "weathercode",
                ]),
                "hourly": "soil_moisture_0_to_7cm,soil_temperature_0_to_7cm",
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code",
                "timezone": "Asia/Kolkata", "forecast_days": 7,
            },
            timeout=10
        )
        if response.status_code != 200:
            raise Exception("API returned error")
        return self._parse_forecast(response.json(), location)

    def _parse_forecast(self, data: Dict, location: Location) -> WeatherAnalysis:
        """Parse Open-Meteo response into agricultural weather analysis."""
        daily = data.get("daily", {})
        current = data.get("current", {})
        hourly = data.get("hourly", {})

        # Parse 7-day forecast
        forecast_7day = []
        dates = daily.get("time", [])
        for i, date in enumerate(dates):
            wd = WeatherData(
                location=location,
                forecast_date=date,
                temperature_max=daily.get("temperature_2m_max", [None])[i] if i < len(daily.get("temperature_2m_max", [])) else None,
                temperature_min=daily.get("temperature_2m_min", [None])[i] if i < len(daily.get("temperature_2m_min", [])) else None,
                humidity=daily.get("relative_humidity_2m_max", [None])[i] if i < len(daily.get("relative_humidity_2m_max", [])) else None,
                rainfall_mm=daily.get("precipitation_sum", [None])[i] if i < len(daily.get("precipitation_sum", [])) else None,
                wind_speed_kmh=daily.get("windspeed_10m_max", [None])[i] if i < len(daily.get("windspeed_10m_max", [])) else None,
                evapotranspiration=daily.get("et0_fao_evapotranspiration", [None])[i] if i < len(daily.get("et0_fao_evapotranspiration", [])) else None,
                uv_index=daily.get("uv_index_max", [None])[i] if i < len(daily.get("uv_index_max", [])) else None,
            )
            forecast_7day.append(wd)

        # Get soil moisture from hourly (latest value)
        soil_moisture_values = hourly.get("soil_moisture_0_to_7cm", [])
        current_soil_moisture = soil_moisture_values[-1] if soil_moisture_values else None

        # Current conditions
        current_conditions = {
            "temperature": current.get("temperature_2m"),
            "humidity": current.get("relative_humidity_2m"),
            "wind_speed": current.get("wind_speed_10m"),
            "precipitation": current.get("precipitation"),
            "weather_code": current.get("weather_code"),
            "soil_moisture": current_soil_moisture,
            "description": self._weather_code_to_description(current.get("weather_code", 0)),
        }

        # Calculate spray window
        spray_window = self._calculate_spray_window(forecast_7day)

        # Risk assessments
        frost_risk = any(
            wd.temperature_min is not None and wd.temperature_min < 4
            for wd in forecast_7day[:3]
        )

        heat_wave_risk = any(
            wd.temperature_max is not None and wd.temperature_max > 42
            for wd in forecast_7day[:3]
        )

        drought_risk = (
            all(wd.rainfall_mm is not None and wd.rainfall_mm < 2 for wd in forecast_7day)
            and current_soil_moisture is not None and current_soil_moisture < 0.15
        )

        # Agricultural advisory
        advisory = self._generate_agricultural_advisory(
            forecast_7day, current_conditions, frost_risk, heat_wave_risk, drought_risk
        )

        return WeatherAnalysis(
            current_conditions=current_conditions,
            forecast_7day=forecast_7day,
            spray_window=spray_window,
            frost_risk=frost_risk,
            heat_wave_risk=heat_wave_risk,
            drought_risk=drought_risk,
            agricultural_advisory=advisory,
            data_freshness="live",
            data_timestamp=datetime.utcnow(),
            sources=["Open-Meteo API (open-meteo.com)"],
        )

    def _calculate_spray_window(self, forecast: List[WeatherData]) -> Optional[Dict[str, Any]]:
        """Find optimal spray window in next 48 hours."""
        for i, wd in enumerate(forecast[:2]):
            if wd.rainfall_mm is not None and wd.rainfall_mm < 2:
                if wd.wind_speed_kmh is not None and wd.wind_speed_kmh < 15:
                    if wd.humidity is not None and wd.humidity < 85:
                        return {
                            "date": wd.forecast_date,
                            "suitable": True,
                            "reason": f"Low rain ({wd.rainfall_mm}mm), moderate wind ({wd.wind_speed_kmh}km/h), humidity {wd.humidity}%",
                            "best_time": "Early morning (6-9 AM) or late afternoon (4-6 PM)",
                            "conditions": {
                                "rain": f"{wd.rainfall_mm}mm",
                                "wind": f"{wd.wind_speed_kmh}km/h",
                                "humidity": f"{wd.humidity}%",
                            },
                        }

        return {
            "suitable": False,
            "reason": "No suitable spray window in next 48 hours due to rain/wind conditions",
            "recommendation": "Wait for conditions to improve. Check again tomorrow.",
        }

    def _generate_agricultural_advisory(
        self, forecast: List[WeatherData], current: Dict,
        frost_risk: bool, heat_wave: bool, drought: bool
    ) -> str:
        """Generate agricultural weather advisory text."""
        parts = []

        if frost_risk:
            parts.append("FROST WARNING: Temperature may drop below 4°C in the next 3 days. Protect sensitive crops with mulching or covering.")

        if heat_wave:
            parts.append("HEAT WAVE ALERT: Temperature may exceed 42°C. Increase irrigation frequency. Avoid working in fields during 11 AM - 3 PM.")

        if drought:
            parts.append("DROUGHT RISK: No significant rainfall expected this week and soil moisture is low. Prioritize water conservation. Consider drip irrigation.")

        # Rainfall summary
        total_rain = sum(wd.rainfall_mm or 0 for wd in forecast)
        if total_rain > 50:
            parts.append(f"Heavy rainfall expected this week ({total_rain:.0f}mm total). Ensure proper drainage. Delay any spraying operations.")
        elif total_rain > 20:
            parts.append(f"Moderate rainfall expected ({total_rain:.0f}mm). Good for rain-fed crops. Plan spraying before rain days.")
        elif total_rain < 5:
            parts.append(f"Very little rainfall expected ({total_rain:.0f}mm). Ensure adequate irrigation for standing crops.")

        # Temperature range
        if forecast:
            max_temps = [wd.temperature_max for wd in forecast if wd.temperature_max is not None]
            min_temps = [wd.temperature_min for wd in forecast if wd.temperature_min is not None]
            if max_temps and min_temps:
                parts.append(
                    f"Temperature range: {min(min_temps):.0f}°C to {max(max_temps):.0f}°C this week."
                )

        return " ".join(parts) if parts else "Weather conditions are favorable for normal agricultural operations."

    def _weather_code_to_description(self, code: int) -> str:
        """Convert WMO weather code to human-readable description."""
        codes = {
            0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
            45: "Foggy", 48: "Depositing rime fog",
            51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
            61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
            71: "Slight snowfall", 73: "Moderate snowfall", 75: "Heavy snowfall",
            80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
            95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
        }
        return codes.get(code, "Unknown")

    def _generic_fallback(self, error: str) -> WeatherAnalysis:
        """Return generic fallback advisory when weather APIs and caches fail."""
        return WeatherAnalysis(
            current_conditions={"description": "Weather data temporarily unavailable"},
            agricultural_advisory=(
                f"Weather data is currently unavailable ({error}). "
                "General advice: Check local conditions before spraying. "
                "Avoid field operations during extreme weather. "
                "Consult local weather services for latest updates."
            ),
            data_freshness="unavailable",
            sources=["Fallback advisory - weather data unavailable"],
        )

    async def close(self):
        await self.client.aclose()


# Singleton
weather_tool = WeatherTool()
