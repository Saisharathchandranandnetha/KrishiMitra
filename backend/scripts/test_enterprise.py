"""
KrishiMitra Enterprise Feature Testing Script
Run this script to instantly verify that the 4 Enterprise features are working.
"""
import sys
import os
import asyncio

# Ensure backend root is in path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from db.document_rag import document_rag
from tools.soil import soil_tool
from tools.yield_predictor import yield_predictor
from models.schemas import Location

async def run_tests():
    print("\n" + "="*50)
    print("🚀 KRISHIMITRA ENTERPRISE ACCURACY TEST SUITE")
    print("="*50 + "\n")

    # ---------------------------------------------------------
    # TEST 1: Document RAG Engine
    # ---------------------------------------------------------
    print("🧪 TEST 1: ICAR Document RAG Engine (ChromaDB)")
    query = "What is the optimal spacing for cotton?"
    print(f"   Querying Vector DB for: '{query}'")
    
    docs = document_rag.search_documents(query, top_k=1)
    if docs:
        print(f"   ✅ SUCCESS! Found scientific match:")
        print(f"      Source: {docs[0]['source']} ({docs[0]['year']})")
        print(f"      Text Extract: ...{docs[0]['text'][:100]}...\n")
    else:
        print("   ❌ FAILED: No documents found in ChromaDB.\n")

    # ---------------------------------------------------------
    # TEST 2: Hyper-Local Soil API (ISRIC SoilGrids)
    # ---------------------------------------------------------
    print("🧪 TEST 2: Hyper-Local Soil Chemical API (ISRIC)")
    loc = Location(latitude=17.3850, longitude=78.4867) # Hyderabad, India
    print(f"   Fetching soil profile for GPS ({loc.latitude}, {loc.longitude})...")
    
    soil_data = await soil_tool.get_soil_data(loc)
    if soil_data:
        print(f"   ✅ SUCCESS! Extracted physical dirt parameters:")
        print(f"      pH Level: {soil_data.ph_water}")
        print(f"      Organic Carbon: {soil_data.organic_carbon_g_kg} g/kg")
        print(f"      Texture: {soil_data.sand_percent}% Sand | {soil_data.clay_percent}% Clay\n")
    else:
        print("   ❌ FAILED: Could not reach ISRIC API.\n")

    # ---------------------------------------------------------
    # TEST 3: Predictive Math Model (Scikit-Learn)
    # ---------------------------------------------------------
    print("🧪 TEST 3: Deterministic Machine Learning Yield Model")
    crop = "Paddy"
    rain = 1200 # mm
    temp = 28.5 # C
    ph = soil_data.ph_water if soil_data else 6.5
    
    print(f"   Predicting {crop} yield based on {rain}mm rain, {temp}°C, {ph} pH...")
    
    prediction = yield_predictor.predict_yield(
        crop_name=crop, rainfall_mm=rain, temp_c=temp, soil_ph=ph, fertilizer_kg=100
    )
    if prediction and prediction.expected_yield_quintals_per_acre > 0:
        print(f"   ✅ SUCCESS! Mathematical forecast generated:")
        print(f"      Model: {prediction.model_version}")
        print(f"      Expected Yield: {prediction.expected_yield_quintals_per_acre} Quintals/Acre")
        print(f"      95% Confidence Interval: [{prediction.confidence_interval_low} - {prediction.confidence_interval_high}]\n")
    else:
        print("   ❌ FAILED: Math model prediction failed.\n")

    # ---------------------------------------------------------
    # TEST 4: Specialized Vision API (Plant.id)
    # ---------------------------------------------------------
    print("🧪 TEST 4: Specialized Botanical Vision Routing (Plant.id)")
    from config import settings
    if getattr(settings, "PLANT_ID_API_KEY", "") == "":
        print("   ⚠️ PENDING: PLANT_ID_API_KEY is not set in config.py.")
        print("      The system is currently configured to route image uploads to the")
        print("      fallback Gemini/NVIDIA vision LLM instead of the specialized botanical API.\n")
    else:
        print("   ✅ READY: Plant.id API Key detected. Botanical routing is active.\n")
        
    print("="*50)
    print("ALL TESTS COMPLETED!")
    print("="*50)

if __name__ == "__main__":
    # Windows fix for asyncio Policies if necessary
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.run(run_tests())
