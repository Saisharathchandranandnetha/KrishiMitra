import time
from typing import Tuple, Dict, Any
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

    async def analyze(self, query: ProcessedQuery) -> Tuple[Dict[str, Any], AgentDecision]:
        start = time.time()
        
        # Determine coordinates (default to central if missing)
        lat = query.location.latitude if (query.location and query.location.latitude) else 23.2599
        lon = query.location.longitude if (query.location and query.location.longitude) else 77.4126
        
        geo_data = self._reverse_geocode(lat, lon)
        
        # Override query location so upstream agents (like Schemes) can use it
        if not query.location:
            from models.schemas import Location
            query.location = Location()
            
        query.location.state = geo_data["state"]
        query.location.district = geo_data["district"]
        
        decision = AgentDecision(agent_name=AgentName.LOCATION_INTELLIGENCE)
        decision.confidence = 0.99
        decision.latency_ms = (time.time() - start) * 1000
        
        # THIS output_summary IS WHAT APPEARS IN THE FRONTEND TRACE
        decision.output_summary = (
            f"Mapped GPS ({lat:.2f}, {lon:.2f}) to {geo_data['district']}, {geo_data['state']}. "
            f"Nearest KVK: {geo_data['nearest_office']}. "
            f"Top crops: {', '.join(geo_data['common_crops'])}."
        )
        
        return geo_data, decision

location_intelligence = LocationIntelligenceAgent()
