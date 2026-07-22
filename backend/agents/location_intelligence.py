import time
from typing import Tuple, Dict, Any, Optional
from models.schemas import ProcessedQuery, AgentDecision, AgentName

class LocationIntelligenceAgent:
    """
    Reverse-geocodes raw GPS coordinates and maps them to local civic infrastructure:
    State, District, Nearest KVK Office, Common Regional Crops, and Endemic Diseases.
    """
    
    # Static geocoding rules for hackathon demonstration. 
    # In production, this would call Mapbox or Google Maps Reverse Geocoding API.
    def _reverse_geocode(self, lat: float, lon: float) -> dict:
        # Hyderabad, TS (Deccan Plateau)
        if 16.0 < lat < 18.0 and 77.0 < lon < 80.0:
            return {
                "state": "Telangana",
                "district": "Ranga Reddy",
                "nearest_office": "KVK Ranga Reddy, CRIDA Campus, Santoshnagar",
                "contact": "040-24531112",
                "common_crops": ["Paddy", "Cotton", "Maize", "Red Gram"],
                "common_diseases": ["Pink Bollworm (Cotton)", "Stem Borer (Paddy)"]
            }
        # Ludhiana, PB (Indo-Gangetic Plain)
        elif 29.0 < lat < 32.0 and 74.0 < lon < 77.0:
            return {
                "state": "Punjab",
                "district": "Ludhiana",
                "nearest_office": "KVK Samrala, Ludhiana",
                "contact": "0162-8261582",
                "common_crops": ["Wheat", "Paddy (Basmati)", "Sugarcane", "Mustard"],
                "common_diseases": ["Yellow Rust (Wheat)", "False Smut (Paddy)"]
            }
        # Nashik, MH (Western Ghats)
        elif 19.0 < lat < 21.0 and 72.0 < lon < 75.0:
            return {
                "state": "Maharashtra",
                "district": "Nashik",
                "nearest_office": "KVK Yashwantrao Chavan Open University, Nashik",
                "contact": "0253-2231226",
                "common_crops": ["Grapes", "Onion", "Soybean", "Pomegranate"],
                "common_diseases": ["Downy Mildew (Grapes)", "Purple Blotch (Onion)"]
            }
        # Guntur, AP (Coastal/Delta)
        elif 15.0 < lat < 17.0 and 79.0 < lon < 81.0:
            return {
                "state": "Andhra Pradesh",
                "district": "Guntur",
                "nearest_office": "KVK Lam, Guntur",
                "contact": "0863-2524053",
                "common_crops": ["Chilli", "Cotton", "Tobacco", "Turmeric"],
                "common_diseases": ["Leaf Curl Virus (Chilli)", "Wilt (Tobacco)"]
            }
        # Default Fallback (Central India)
        else:
            return {
                "state": "Madhya Pradesh",
                "district": "Bhopal",
                "nearest_office": "KVK Bhopal, ICAR-CIAE",
                "contact": "0755-2733474",
                "common_crops": ["Soybean", "Wheat", "Gram"],
                "common_diseases": ["Yellow Mosaic Virus (Soybean)"]
            }

    def _center_for_state(self, state: str) -> Optional[tuple[float, float]]:
        """Return approximate state-center coordinates for weather and market tools."""
        state_key = (state or "").strip().lower().replace("_", " ")
        centers = {
            "telangana": (17.385, 78.4867),
            "andhra pradesh": (16.5062, 80.6480),
            "karnataka": (12.9716, 77.5946),
            "tamil nadu": (13.0827, 80.2707),
            "maharashtra": (19.0760, 72.8777),
            "madhya pradesh": (23.2599, 77.4126),
            "uttar pradesh": (26.8467, 80.9462),
            "punjab": (30.9010, 75.8573),
            "rajasthan": (26.9124, 75.7873),
            "gujarat": (23.0225, 72.5714),
            "west bengal": (22.5726, 88.3639),
            "odisha": (20.2961, 85.8245),
            "bihar": (25.5941, 85.1376),
            "kerala": (9.9312, 76.2673),
        }
        return centers.get(state_key)

    async def analyze(self, query: ProcessedQuery) -> Tuple[Dict[str, Any], AgentDecision]:
        start = time.time()

        # Ensure location object exists for upstream agents.
        if not query.location:
            from models.schemas import Location
            query.location = Location()

        lat = query.location.latitude
        lon = query.location.longitude

        # Prefer explicit user location entities from query text when present.
        if query.location.state or query.location.district:
            geo_data = {
                "state": query.location.state or "Unknown",
                "district": query.location.district or "Unknown",
                "nearest_office": "Nearest KVK can be found via district agriculture office",
                "contact": "Local agriculture helpline",
                "common_crops": [],
                "common_diseases": [],
            }
            # Fill approximate coordinates only when latitude/longitude are missing.
            if (lat is None or lon is None) and query.location.state:
                center = self._center_for_state(query.location.state)
                if center:
                    lat, lon = center
                    query.location.latitude = lat
                    query.location.longitude = lon
        elif lat is not None and lon is not None:
            # Use reverse geocoding only when coordinates are actually provided.
            geo_data = self._reverse_geocode(lat, lon)
            query.location.state = geo_data["state"]
            query.location.district = geo_data["district"]
        else:
            # Avoid forcing a wrong fallback district/state when no location evidence exists.
            geo_data = {
                "state": "Unknown",
                "district": "Unknown",
                "nearest_office": "Location required to suggest nearest KVK",
                "contact": "Share district or GPS for local recommendations",
                "common_crops": [],
                "common_diseases": [],
            }
        
        decision = AgentDecision(agent_name=AgentName.LOCATION_INTELLIGENCE)
        decision.confidence = 0.99
        decision.latency_ms = (time.time() - start) * 1000

        lat_txt = f"{lat:.2f}" if isinstance(lat, (int, float)) else "NA"
        lon_txt = f"{lon:.2f}" if isinstance(lon, (int, float)) else "NA"

        # THIS output_summary IS WHAT APPEARS IN THE FRONTEND TRACE
        decision.output_summary = (
            f"Mapped location ({lat_txt}, {lon_txt}) to {geo_data['district']}, {geo_data['state']}. "
            f"Nearest KVK: {geo_data['nearest_office']}. "
            f"Top crops: {', '.join(geo_data['common_crops']) if geo_data['common_crops'] else 'N/A'}."
        )
        
        return geo_data, decision

location_intelligence = LocationIntelligenceAgent()
