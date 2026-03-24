"""
KrishiMitra ML Yield Predictor
Loads the trained Scikit-Learn Math Model to calculate deterministic
crop yields based on localized weather and soil chemistry.
"""
import os
import joblib
import numpy as np
import pandas as pd
from models.schemas import YieldPrediction

class YieldPredictorTool:
    def __init__(self):
        self.model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ml_models", "yield_model.pkl")
        self.model = None
        self._load_model()
        
    def _load_model(self):
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
            print("📈 Loaded Enterprise ML Math Model (RandomForestRegressor)")
        else:
            print(f"⚠️ Yield Model not found at {self.model_path}. Run training script.")

    def predict_yield(
        self, crop_name: str, rainfall_mm: float, 
        temp_c: float, soil_ph: float, fertilizer_kg: float = 100.0
    ) -> YieldPrediction:
        """Calculate deterministic yield estimate using ML."""
        
        # Mapping used during training
        crop_map = {"cotton": 0, "paddy": 1, "wheat": 2, "soybean": 3}
        crop_id = crop_map.get(crop_name.lower(), -1)
        
        if crop_id == -1 or not self.model:
            # Fallback to heuristics for unsupported crops or missing model
            return self._fallback_prediction(crop_name)
            
        # Format input for scikit-learn using a DataFrame to prevent UserWarnings about valid feature names
        X = pd.DataFrame([{
            'crop_id': crop_id, 
            'rainfall_mm': rainfall_mm, 
            'temperature_c': temp_c, 
            'soil_ph': soil_ph, 
            'fertilizer_kg': fertilizer_kg
        }])
        
        # Predict
        prediction = self.model.predict(X)[0]
        
        # Calculate standard deviation of tree predictions for confidence intervals
        # Pass .values to suppress inner tree warnings if they occur
        tree_predictions = np.array([tree.predict(X.values)[0] for tree in self.model.estimators_])
        std_dev = np.std(tree_predictions)
        
        return YieldPrediction(
            crop_name=crop_name.capitalize(),
            expected_yield_quintals_per_acre=round(prediction, 1),
            confidence_interval_low=round(prediction - (1.96 * std_dev), 1),
            confidence_interval_high=round(prediction + (1.96 * std_dev), 1),
            model_version="KrishiMitra RandomForestRegressor v1.0",
            sources=["Historical Crop Database (Synthetic)"]
        )
        
    def _fallback_prediction(self, crop: str) -> YieldPrediction:
        typical_yields = {"cotton": 8, "paddy": 25, "wheat": 20, "soybean": 10, "chilli": 15, "maize": 22}
        y = typical_yields.get(crop.lower(), 15)
        return YieldPrediction(
            crop_name=crop.capitalize(),
            expected_yield_quintals_per_acre=float(y),
            confidence_interval_low=float(y * 0.8),
            confidence_interval_high=float(y * 1.2),
            model_version="Heuristic Average (Fallback)",
            sources=["General Agronomic Averages"]
        )

# Singleton
yield_predictor = YieldPredictorTool()
