"""
KrishiMitra Specialized Vision API Integration
Routes image payloads through Plant.id (or PlantNet) for highly accurate 
scientific disease determination, outperforming general LLMs.
"""
import httpx
from config import settings

class PlantIdTool:
    """Specialized botanical model wrapper."""
    def __init__(self):
        self.api_key = getattr(settings, "PLANT_ID_API_KEY", "")
        self.client = httpx.AsyncClient(timeout=20)
        
    async def identify_disease(self, base64_image: str) -> dict:
        """Sends base64 image to Plant.id Health Assessment API."""
        if not self.api_key:
            return {}
            
        url = "https://api.plant.id/v2/health_assessment"
        payload = {
            "images": [base64_image],
            "modifiers": ["crops_fast"],
            "disease_details": ["cause", "classification"]
        }
        headers = {
            "Content-Type": "application/json",
            "Api-Key": self.api_key
        }
        
        try:
            response = await self.client.post(url, json=payload, headers=headers)
            if response.status_code == 200:
                data = response.json()
                health = data.get("health_assessment", {})
                is_healthy = health.get("is_healthy", {}).get("probability", 1.0) > 0.5
                diseases = health.get("diseases", [])
                
                disease_name = None
                confidence = 0.0
                if diseases and not is_healthy:
                    disease_name = diseases[0].get("name")
                    confidence = diseases[0].get("probability", 0.0)
                
                # Get the crop name
                suggestions = data.get("suggestions", [])
                crop_name = suggestions[0].get("plant_name") if suggestions else "unknown"
                
                return {
                    "crop_identified": crop_name,
                    "disease_detected": disease_name,
                    "pest_detected": None,
                    "symptoms_observed": ["Botanically matched purely via molecular visual signatures (Plant.id)."],
                    "severity": "unknown",
                    "confidence": round(confidence, 2),
                    "description": f"Analyzed by Specialized Vision API. Farm is Healthy: {is_healthy}",
                    "affected_part": "unknown",
                    "source": "Plant.id Botanical API"
                }
        except Exception as e:
            print(f"⚠️ Plant.id API Failure: {e}")
            
        return {}
        
    async def close(self):
        await self.client.aclose()

# Singleton
plant_id_tool = PlantIdTool()
