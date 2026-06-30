import joblib
import pandas as pd
import numpy as np

# Load artifacts
try:
    model = joblib.load('models/model.pkl')
    pipeline = joblib.load('models/pipeline.pkl')
    feature_names = joblib.load('models/feature_names.pkl')
except Exception as e:
    print(f"Error loading model artifacts: {e}")
    model = None

def make_prediction(input_data: dict):
    if not model:
        raise ValueError("Model artifacts not loaded properly.")
    
    # Create DataFrame from input
    df = pd.DataFrame([input_data])
    
    # Preprocessing handled entirely by Pipeline
    X_processed = pipeline.transform(df)
    
    # Predict
    probabilities = model.predict_proba(X_processed)[0]
    
    # Approach B: Threshold adjustment for High risk
    high_idx = list(model.classes_).index('High')
    if probabilities[high_idx] > 0.25:
        risk_level = 'High'
    else:
        risk_level = str(model.classes_[np.argmax(probabilities)])
    
    # Structure probabilities dict safely matching standard class labels
    prob_dict = {str(cls): float(prob) for cls, prob in zip(model.classes_, probabilities)}
    
    # Simple Explainability: Feature Contributions for this specific instance
    importances = model.feature_importances_
    feature_importance_dict = dict(zip(feature_names, importances))
    
    risky_factors = {}
    
    if input_data.get('Password_Reuse') == 'Yes':
        risky_factors['Password_Reuse'] = feature_importance_dict.get('Password_Reuse', 0)
    if input_data.get('Public_WiFi_Usage') == 'Yes':
        risky_factors['Public_WiFi_Usage'] = feature_importance_dict.get('Public_WiFi_Usage', 0)
    if input_data.get('Two_Factor_Authentication') == 'No':
        risky_factors['Two_Factor_Authentication'] = feature_importance_dict.get('Two_Factor_Authentication', 0)
    if input_data.get('Previous_Cyber_Incident') == 'Yes':
        risky_factors['Previous_Cyber_Incident'] = feature_importance_dict.get('Previous_Cyber_Incident', 0)
    if input_data.get('Cybersecurity_Awareness') == 'Low':
        risky_factors['Cybersecurity_Awareness'] = feature_importance_dict.get('Cybersecurity_Awareness', 0)
    if input_data.get('Phishing_Awareness') == 'Low':
        risky_factors['Phishing_Awareness'] = feature_importance_dict.get('Phishing_Awareness', 0)
    try:
        if float(input_data.get('Suspicious_Link_Clicks', 0)) > 0:
            risky_factors['Suspicious_Link_Clicks'] = feature_importance_dict.get('Suspicious_Link_Clicks', 0)
    except (ValueError, TypeError):
        pass
    try:
        if float(input_data.get('Social_Media_Usage_Hours', 0)) > 4:
            risky_factors['Social_Media_Usage_Hours'] = feature_importance_dict.get('Social_Media_Usage_Hours', 0)
    except (ValueError, TypeError):
        pass
    if input_data.get('Mobile_Money_Usage_Frequency') == 'Daily':
        risky_factors['Mobile_Money_Usage_Frequency'] = feature_importance_dict.get('Mobile_Money_Usage_Frequency', 0)
    if input_data.get('Internet_Usage_Frequency') in ['Several times daily', 'Daily']:
        risky_factors['Internet_Usage_Frequency'] = feature_importance_dict.get('Internet_Usage_Frequency', 0)
        
    # Sort descending
    sorted_risky = sorted(risky_factors.items(), key=lambda x: x[1], reverse=True)[:5]
    top_reasons = [{"feature": k, "score": float(v)} for k, v in sorted_risky]
    
    return {
        "riskLevel": risk_level,
        "probabilities": {
            "Low": prob_dict.get('Low', 0.0),
            "Medium": prob_dict.get('Medium', 0.0),
            "High": prob_dict.get('High', 0.0)
        },
        "explanations": top_reasons
    }

def get_feature_importance():
    if not model:
        raise ValueError("Model artifacts not loaded properly.")
    
    importances = model.feature_importances_
    feature_importance_dict = dict(zip(feature_names, importances))
    
    # Sort descending
    sorted_importance = {k: float(v) for k, v in sorted(feature_importance_dict.items(), key=lambda item: item[1], reverse=True)}
    
    # Return top 10 for simplicity
    return dict(list(sorted_importance.items())[:10])
