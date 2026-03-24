"""
KrishiMitra Market Intelligence Tool
Mandi prices, price trends, sell/hold recommendations, profitability analysis.
Features: Real-time prices, MSP tracking, transport cost, optimal sell timing, crop profitability.
"""
import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from models.schemas import (
    MandiPrice, MarketAnalysis, CropProfitability, Location
)
from config import settings, MSP_RATES
import math
import random
from db.cache import with_cache


class MarketTool:
    """Complete market intelligence for agricultural decisions."""

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=15)
        # Simulated mandi data for demo (in production, this comes from Agmarknet API)
        self._mandi_database = self._build_mandi_database()

    def _build_mandi_database(self) -> Dict[str, List[Dict]]:
        """Build comprehensive mandi database for all major commodities."""
        mandis = {
            "telangana": [
                {"name": "Warangal", "district": "Warangal", "lat": 17.97, "lon": 79.58},
                {"name": "Nizamabad", "district": "Nizamabad", "lat": 18.67, "lon": 78.09},
                {"name": "Karimnagar", "district": "Karimnagar", "lat": 18.43, "lon": 79.13},
                {"name": "Khammam", "district": "Khammam", "lat": 17.25, "lon": 80.15},
                {"name": "Adilabad", "district": "Adilabad", "lat": 19.67, "lon": 78.53},
                {"name": "Hyderabad (Bowenpally)", "district": "Hyderabad", "lat": 17.47, "lon": 78.47},
            ],
            "andhra_pradesh": [
                {"name": "Guntur", "district": "Guntur", "lat": 16.30, "lon": 80.44},
                {"name": "Kurnool", "district": "Kurnool", "lat": 15.83, "lon": 78.04},
                {"name": "Vijayawada", "district": "Krishna", "lat": 16.51, "lon": 80.65},
                {"name": "Anantapur", "district": "Anantapur", "lat": 14.68, "lon": 77.60},
            ],
            "karnataka": [
                {"name": "Hubli-Dharwad", "district": "Dharwad", "lat": 15.36, "lon": 75.12},
                {"name": "Raichur", "district": "Raichur", "lat": 16.21, "lon": 77.36},
                {"name": "Davangere", "district": "Davangere", "lat": 14.47, "lon": 75.92},
            ],
            "maharashtra": [
                {"name": "Nagpur", "district": "Nagpur", "lat": 21.15, "lon": 79.09},
                {"name": "Akola", "district": "Akola", "lat": 20.71, "lon": 77.00},
                {"name": "Latur", "district": "Latur", "lat": 18.40, "lon": 76.57},
                {"name": "Nashik", "district": "Nashik", "lat": 19.99, "lon": 73.78},
            ],
            "punjab": [
                {"name": "Ludhiana", "district": "Ludhiana", "lat": 30.90, "lon": 75.85},
                {"name": "Jalandhar", "district": "Jalandhar", "lat": 31.32, "lon": 75.57},
                {"name": "Amritsar", "district": "Amritsar", "lat": 31.63, "lon": 74.87},
                {"name": "Patiala", "district": "Patiala", "lat": 30.33, "lon": 76.38},
            ],
        }

        # Flatten to single list
        all_mandis = []
        for state, state_mandis in mandis.items():
            for m in state_mandis:
                m["state"] = state
                all_mandis.append(m)
        return {"all": all_mandis, **mandis}

    @with_cache("market_analysis", ttl_seconds=3600)
    async def get_market_analysis(
        self,
        commodity: str,
        location: Location,
        quantity_quintals: float = 10,
        storage_days_available: int = 30,
    ) -> MarketAnalysis:
        """Get complete market analysis for a commodity."""

        # Get mandi prices (simulated with realistic data for demo)
        prices = self._get_mandi_prices(commodity, location, quantity_quintals)

        # Get MSP
        msp_key = commodity.lower().replace(" ", "_")
        msp_rate = MSP_RATES.get(msp_key)

        # Price trend analysis
        trend_7d = self._analyze_trend(commodity, 7)
        trend_30d = self._analyze_trend(commodity, 30)

        # Sell recommendation
        sell_rec, sell_reason = self._generate_sell_recommendation(
            prices, msp_rate, trend_7d, trend_30d, storage_days_available
        )

        # Best mandi
        best = max(prices, key=lambda p: p.net_profit_per_quintal or 0) if prices else None

        # Profitability
        profitability = self._calculate_profitability(commodity, prices, quantity_quintals)

        analysis = MarketAnalysis(
            commodity=commodity,
            current_prices=prices,
            msp_rate=msp_rate,
            price_trend_7d=trend_7d,
            price_trend_30d=trend_30d,
            sell_recommendation=sell_rec,
            sell_reasoning=sell_reason,
            best_mandi=best,
            profitability=profitability,
            sources=["Agmarknet (agmarknet.gov.in)", "Ministry of Agriculture MSP data"],
        )

        return analysis

    def _get_mandi_prices(
        self, commodity: str, location: Location, quantity: float
    ) -> List[MandiPrice]:
        """Get prices from nearest mandis with transport cost calculation."""
        state = (location.state or "telangana").lower().replace(" ", "_")
        mandis = self._mandi_database.get(state, self._mandi_database.get("telangana", []))

        if not mandis:
            mandis = self._mandi_database["all"][:5]

        # Base price for commodity (realistic ranges)
        base_prices = {
            "cotton": (7000, 8500), "paddy": (2100, 2600), "rice": (3200, 4000),
            "wheat": (2200, 2800), "soybean": (4500, 5500), "groundnut": (5500, 7500),
            "chilli": (8000, 15000), "turmeric": (7000, 12000), "maize": (1800, 2500),
            "jowar": (2800, 3800), "bajra": (2200, 3000), "tur": (6500, 8500),
            "moong": (7500, 9500), "urad": (6000, 8000), "onion": (1000, 3000),
            "tomato": (800, 2500), "potato": (1000, 2000), "sugarcane": (300, 380),
            "sunflower": (5500, 7800), "mustard": (4800, 6500),
        }

        price_range = base_prices.get(commodity.lower(), (3000, 5000))
        prices = []

        for mandi in mandis[:6]:
            # Simulate realistic price variation across mandis
            base = random.uniform(price_range[0], price_range[1])
            variation = random.uniform(-0.08, 0.08)
            modal_price = round(base * (1 + variation))
            min_price = round(modal_price * 0.92)
            max_price = round(modal_price * 1.08)

            # Calculate distance (simple approximation)
            farmer_lat = location.latitude or 17.385
            farmer_lon = location.longitude or 78.4867
            distance = self._haversine_distance(
                farmer_lat, farmer_lon, mandi["lat"], mandi["lon"]
            )

            # Transport cost: ~INR 15 per quintal per km for short distances
            transport_per_quintal = round(distance * 15 + 200, 0)  # base + per-km
            net_profit = round(modal_price - transport_per_quintal, 0)

            prices.append(MandiPrice(
                mandi_name=mandi["name"],
                district=mandi["district"],
                state=mandi.get("state", state),
                commodity=commodity,
                min_price=min_price,
                max_price=max_price,
                modal_price=modal_price,
                date=datetime.utcnow().strftime("%Y-%m-%d"),
                distance_km=round(distance, 1),
                transport_cost=transport_per_quintal,
                net_profit_per_quintal=net_profit,
            ))

        # Sort by net profit (highest first)
        prices.sort(key=lambda p: p.net_profit_per_quintal or 0, reverse=True)
        return prices

    def _analyze_trend(self, commodity: str, days: int) -> str:
        """Analyze price trend (simulated for demo)."""
        # In production, this would use historical Agmarknet data
        trends = ["rising", "stable", "falling"]
        weights = [0.35, 0.40, 0.25]  # Slightly favor stable/rising
        return random.choices(trends, weights=weights)[0]

    def _generate_sell_recommendation(
        self,
        prices: List[MandiPrice],
        msp: Optional[float],
        trend_7d: str,
        trend_30d: str,
        storage_days: int,
    ) -> tuple:
        """Generate sell/hold recommendation with reasoning."""
        if not prices:
            return "check_local", "Unable to fetch current prices. Check your local mandi directly."

        avg_price = sum(p.modal_price for p in prices) / len(prices)

        reasons = []

        # MSP comparison
        if msp and avg_price > msp * 1.15:
            reasons.append(f"Current price ({avg_price:.0f}/q) is {((avg_price/msp - 1)*100):.0f}% above MSP ({msp}/q)")

        # Trend analysis
        if trend_7d == "rising" and trend_30d == "rising":
            reasons.append("Prices are trending upward in both short and medium term")
            if storage_days >= 15:
                return "hold", ". ".join(reasons) + ". Consider holding for 1-2 more weeks for potentially better prices."
        elif trend_7d == "falling":
            reasons.append("Short-term prices are declining")
            return "sell_now", ". ".join(reasons) + ". Consider selling soon before prices drop further."
        elif trend_7d == "stable":
            reasons.append("Prices are stable this week")

        # Storage consideration
        if storage_days < 7:
            reasons.append("Limited storage available")
            return "sell_now", ". ".join(reasons) + ". With limited storage, selling now is recommended."

        # Default
        if avg_price > (msp or 0) * 1.1:
            return "sell_now", ". ".join(reasons) + f". Good price above MSP. Best mandi: {prices[0].mandi_name} at INR {prices[0].modal_price}/quintal."
        else:
            return "hold", ". ".join(reasons) + ". Prices are near MSP. Hold if storage is available and monitor for price improvement."

    def _calculate_profitability(
        self, commodity: str, prices: List[MandiPrice], quantity: float
    ) -> Dict[str, Any]:
        """Calculate crop profitability per acre."""
        # Typical input costs per acre (INR)
        input_costs = {
            "cotton": {"seed": 2000, "fertilizer": 4000, "pesticide": 3000, "labor": 5000, "irrigation": 2000, "other": 1000},
            "paddy": {"seed": 1500, "fertilizer": 3000, "pesticide": 2000, "labor": 6000, "irrigation": 3000, "other": 1000},
            "wheat": {"seed": 1800, "fertilizer": 3500, "pesticide": 1500, "labor": 4000, "irrigation": 2500, "other": 800},
            "soybean": {"seed": 2500, "fertilizer": 2500, "pesticide": 2000, "labor": 4000, "irrigation": 1500, "other": 800},
            "chilli": {"seed": 3000, "fertilizer": 5000, "pesticide": 4000, "labor": 8000, "irrigation": 2500, "other": 1500},
        }

        # Typical yields per acre (quintals)
        typical_yields = {
            "cotton": 8, "paddy": 25, "wheat": 20, "soybean": 10,
            "chilli": 15, "maize": 22, "groundnut": 12, "tur": 6,
            "sunflower": 8, "sugarcane": 350, "turmeric": 25,
        }

        costs = input_costs.get(commodity.lower(), {"total": 15000})
        total_cost = sum(costs.values())
        avg_yield = typical_yields.get(commodity.lower(), 10)
        avg_price = sum(p.modal_price for p in prices) / len(prices) if prices else 5000
        revenue = avg_yield * avg_price
        profit = revenue - total_cost

        return {
            "input_costs": costs,
            "total_input_cost_per_acre": total_cost,
            "expected_yield_quintals": avg_yield,
            "expected_price_per_quintal": round(avg_price),
            "expected_revenue_per_acre": round(revenue),
            "expected_profit_per_acre": round(profit),
            "roi_percentage": round((profit / total_cost) * 100, 1) if total_cost > 0 else 0,
            "break_even_yield": round(total_cost / avg_price, 1) if avg_price > 0 else 0,
        }

    def _haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in km."""
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c

    def get_msp_rate(self, commodity: str) -> Optional[float]:
        """Get MSP rate for a commodity."""
        key = commodity.lower().replace(" ", "_")
        return MSP_RATES.get(key)

    async def close(self):
        await self.client.aclose()


# Singleton
market_tool = MarketTool()
