from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
import joblib
import os
import pandas as pd
from intelligence import LaunchLensIntelligence
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="LaunchLens AI API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Intelligence Engine
intel_engine = None

class ProductRequest(BaseModel):
    name: str
    category: str
    price: float
    marketing_budget: float
    features: Dict[str, Any]

@app.on_event("startup")
def startup_event():
    global intel_engine
    intel_engine = LaunchLensIntelligence()
    
    # Check if model exists, if not, inform (actual training usually happens offline)
    if not os.path.exists('backend/models/success_predictor.joblib'):
        print("Warning: Success predictor model not found. API will use simulation mode.")

@app.get("/")
def read_root():
    return {"status": "LaunchLens API Online", "version": "1.0.0"}

@app.post("/predict")
async def predict_success(req: ProductRequest):
    try:
        # 1. Gather Market Intelligence
        market_signals = intel_engine.get_market_intelligence(req.name, req.category)
        
        # 2. Prepare Features for ML Model
        # Map category features to a unified 'spec_score' for the simple XGBoost model
        # In a complex system, each category would have its own specific model or more inputs
        spec_score = 0.7 # Default
        if req.category == 'mobile':
            # Example heuristic: higher specs = higher spec score
            battery = req.features.get('battery', 4500)
            spec_score = min(0.95, battery / 7000)
        elif req.category == 'bag':
            spec_score = min(0.9, req.features.get('capacity', 25) / 100)
        
        # 3. ML Inference
        if os.path.exists('backend/models/success_predictor.joblib'):
            model = joblib.load('backend/models/success_predictor.joblib')
            encoder = joblib.load('backend/models/category_encoder.joblib')
            
            # Feature ordering: price, marketing_budget, competition_level, sentiment, demand, spec_score, category_encoded
            feature_data = {
                "price": req.price,
                "marketing_budget": req.marketing_budget,
                "competition_level": market_signals['competition'],
                "sentiment": market_signals['sentiment'],
                "demand": market_signals['demand'],
                "spec_score": spec_score,
                "category_encoded": encoder.transform([req.category])[0]
            }
            
            X = pd.DataFrame([feature_data])
            # Ensure column order matches training
            # price, marketing_budget, competition_level, sentiment, demand, spec_score, category_encoded
            
            success_prob = float(model.predict_proba(X)[0][1])
            f_importance = joblib.load('backend/models/feature_importance.joblib')
        else:
            # Simulation Mode
            print("Running in simulation mode...")
            success_prob = market_signals['sentiment'] * 0.4 + (market_signals['demand'] / 100) * 0.4 + (req.marketing_budget / 500) * 0.2
            f_importance = {"Price": 25, "Budget": 30, "Spec Match": 15, "Competition": 10, "Market Sentiment": 20}

        return {
            "product_name": req.name,
            "success_probability": round(success_prob * 100, 2),
            "risk_level": "Low" if success_prob > 0.75 else "Moderate" if success_prob > 0.6 else "High",
            "market_signals": market_signals,
            "feature_importance": f_importance,
            "viability_score": round(success_prob * 10, 1),
            "recommendation": generate_recommendation(req, market_signals, success_prob)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def generate_recommendation(req, signals, prob):
    if prob > 0.75:
        return f"Market conditions are highly favorable for {req.name}. High search demand and positive sentiment suggest a strong product-market fit. Proceed with planned marketing budget."
    elif prob > 0.6:
        return f"Moderate viability. While sentiment is positive, competition level ({signals['competition']:.1f}) is significant. Consider focusing on niche features or increasing the marketing budget."
    else:
        return f"Caution advised. Current signals show low market readiness or high price-to-sentiment mismatch. We recommend refining the product specs or conducting more A/B testing on pricing."

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
