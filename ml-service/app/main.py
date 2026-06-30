from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .schemas import HouseholdInput, PredictionResponse
from .predict import make_prediction, get_feature_importance
import joblib
import json
import os

app = FastAPI(title="Cybersecurity Risk Prediction ML Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "ML Prediction Service"}

@app.post("/predict", response_model=PredictionResponse)
def predict_risk(household: HouseholdInput):
    try:
        input_data = household.model_dump()
        result = make_prediction(input_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics")
def get_metrics():
    metrics_path = "models/metrics.json"
    if os.path.exists(metrics_path):
        with open(metrics_path, "r") as f:
            metrics_data = json.load(f)
            metrics_data["model_version"] = "v2.0-RandomForest"
            return metrics_data
    else:
        return {"error": "Metrics file not found. Train model first."}

@app.get("/feature-importance")
def feature_importance():
    try:
        return get_feature_importance()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/retrain")
def retrain_model():
    try:
        import subprocess
        # Run train.py in the background
        # For a production system this would use Celery/Redis
        # but for this scale, subprocess works.
        process = subprocess.Popen(["python", "train.py"])
        return {"message": "Model retraining triggered successfully in the background.", "version": "v1.1-training"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start retraining: {str(e)}")
