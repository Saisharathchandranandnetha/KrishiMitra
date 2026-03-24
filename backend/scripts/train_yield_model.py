"""
KrishiMitra Training Script for ML Yield Predictor
Generates synthetic structural data for 20 years of Indian agriculture
and trains a scikit-learn RandomForestRegressor.
"""
import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib

def generate_synthetic_data(samples=5000):
    print(f"Generating {samples} synthetic crop historical records...")
    np.random.seed(42)
    
    # We map crop strings to integers for the basic model to digest
    # 0=Cotton, 1=Paddy, 2=Wheat, 3=Soybean
    crops = np.random.choice([0, 1, 2, 3], size=samples)
    
    # Simulate weather & soil
    rainfall = np.random.uniform(400, 1500, size=samples) # mm
    temp_avg = np.random.uniform(22, 35, size=samples)    # Celsius
    soil_ph = np.random.uniform(5.5, 8.5, size=samples)
    fertilizer = np.random.uniform(50, 200, size=samples) # kg/acre NPK
    
    # Calculate synthetic yield (quintals/acre) based on rough realistic functions
    yields = []
    for i in range(samples):
        crop = crops[i]
        r = rainfall[i]
        t = temp_avg[i]
        ph = soil_ph[i]
        f = fertilizer[i]
        
        y = 0.0
        if crop == 0: # Cotton (Requires moderate rain, good heat)
            base = 8.0
            r_mod = 1.2 if 600 < r < 1000 else 0.8
            t_mod = 1.1 if 25 < t < 32 else 0.9
            f_mod = (f / 100) * 0.5
            y = base * r_mod * t_mod + f_mod
        elif crop == 1: # Paddy (requires high rain)
            base = 25.0
            r_mod = 1.3 if r > 1000 else 0.6 # heavy penalty for low rain
            t_mod = 1.0 if 24 < t < 30 else 0.85
            f_mod = (f / 120) * 0.6
            y = base * r_mod * t_mod + f_mod
        elif crop == 2: # Wheat (moderate cold)
            base = 20.0
            r_mod = 1.0 if 400 < r < 800 else 0.7
            t_mod = 1.2 if 20 < t < 26 else 0.6 # penalize high temps
            f_mod = (f / 90) * 0.7
            y = base * r_mod * t_mod + f_mod
        elif crop == 3: # Soybean
            base = 10.0
            r_mod = 1.1 if 700 < r < 1200 else 0.8
            t_mod = 1.0 if 22 < t < 30 else 0.8
            f_mod = (f / 80) * 0.4
            y = base * r_mod * t_mod + f_mod
            
        # Add random noise for reality (-15% to +15%)
        noise = np.random.uniform(0.85, 1.15)
        yields.append(round(y * noise, 1))

    df = pd.DataFrame({
        'crop_id': crops,
        'rainfall_mm': rainfall,
        'temperature_c': temp_avg,
        'soil_ph': soil_ph,
        'fertilizer_kg': fertilizer,
        'yield_quintals': yields
    })
    return df

def train_model():
    print("Initializing KrishiMitra Machine Learning Pipeline...")
    
    # 1. Generate Training Data
    df = generate_synthetic_data()
    
    X = df.drop('yield_quintals', axis=1)
    y = df['yield_quintals']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 2. Train Random Forest (Traditional Deterministic Math Model)
    print("Training RandomForestRegressor on 5,000 historical data points...")
    model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
    model.fit(X_train, y_train)
    
    # 3. Evaluate
    predictions = model.predict(X_test)
    r2 = r2_score(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    
    print(f"✅ Model Training Complete!")
    print(f"📊 R-Squared Accuracy: {r2:.3f} (Values > 0.8 are excellent)")
    print(f"📉 RMSE: {rmse:.2f} Quintals/Acre error margin")
    
    # 4. Save the Model
    os.makedirs("ml_models", exist_ok=True)
    model_path = os.path.join("ml_models", "yield_model.pkl")
    joblib.dump(model, model_path)
    print(f"💾 Model artifact saved to: {model_path}")
    print("This mathematical model will now be used by the Orchestrator for deterministic yield forecasting instead of LLM guessing.")

if __name__ == "__main__":
    train_model()
