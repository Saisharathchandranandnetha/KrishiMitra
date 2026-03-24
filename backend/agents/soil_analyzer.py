"""
KrishiMitra Soil Analyzer Agent
Interprets raw chemical soil data from the ISRIC SoilGrids API.
"""
import time
from typing import Tuple, Optional
from models.schemas import ProcessedQuery, AgentDecision, AgentName, SoilAnalysis, SoilData
from tools.soil import soil_tool

class SoilAnalyzerAgent:
    """Agent responsible for translating scientific soil data into practical advice."""
    
    async def analyze(self, query: ProcessedQuery) -> Tuple[Optional[SoilAnalysis], AgentDecision]:
        start_time = time.time()
        decision = AgentDecision(agent_name=AgentName.SOIL_ANALYZER) 
        
        try:
            # We ONLY run this if we possess strict GPS coordinates 
            if not query.location or not query.location.latitude:
                decision.output_summary = "Skipped Soil API: No precise GPS coordinates attached to request."
                return None, decision

            # Fetch the scientific data
            soil_data = await soil_tool.get_soil_data(query.location)
            
            if not soil_data:
                decision.output_summary = "Failed to retrieve soil data from ISRIC endpoint."
                return None, decision
                
            # Perform programmatic chemical interpretation
            recommendations = []
            
            if soil_data.ph_water:
                if soil_data.ph_water < 5.5:
                    recommendations.append(f"🔴 Your soil is HIGHLY ACIDIC (pH {soil_data.ph_water}). You MUST apply Agricultural Lime before planting to unlock nutrients.")
                elif soil_data.ph_water > 7.5:
                    recommendations.append(f"🟠 Your soil is ALKALINE (pH {soil_data.ph_water}). Apply Gypsum or elemental sulfur. Avoid crops extremely sensitive to Iron deficiency.")
                else:
                    recommendations.append(f"🟢 Your soil pH is OPTIMAL ({soil_data.ph_water}). Perfect for most major indicator crops.")
                    
            if soil_data.organic_carbon_g_kg:
                if soil_data.organic_carbon_g_kg < 10:
                    recommendations.append("🟠 Soil Organic Carbon is LOW. You heavily rely on synthetic fertilizers. Please mix in Farm Yard Manure (FYM).")
                else:
                    recommendations.append("🟢 Good Organic Carbon levels detected. Your soil health is stable.")
                    
            if soil_data.sand_percent and soil_data.clay_percent:
                if soil_data.clay_percent > 40:
                    recommendations.append("💧 HEAVY CLAY detected. High water retention. Avoid over-irrigating to prevent root rot.")
                elif soil_data.sand_percent > 60:
                    recommendations.append("🏜️ SANDY SOIL detected. Water drains too fast. You will need frequent, light irrigation." )

            rec_text = " ".join(recommendations)
            
            analysis = SoilAnalysis(
                data=soil_data,
                general_recommendation=rec_text,
                sources=["ISRIC World Soil Information (SoilGrids)"]
            )
            
            decision.confidence = 0.95 # Hard chemical data is extremely confident
            decision.latency_ms = (time.time() - start_time) * 1000
            decision.output_summary = f"Retrieved chemical data: pH {soil_data.ph_water}, SOC {soil_data.organic_carbon_g_kg}"
            
            return analysis, decision
            
        except Exception as e:
            decision.error = str(e)
            return None, decision

# Singleton
soil_analyzer = SoilAnalyzerAgent()
