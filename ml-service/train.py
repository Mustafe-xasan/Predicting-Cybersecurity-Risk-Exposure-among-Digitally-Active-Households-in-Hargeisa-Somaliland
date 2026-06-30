import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OrdinalEncoder, OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_auc_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import joblib
import json

# 1. Load Data
df = pd.read_csv('data/Group4_Revised_Cybersecurity_Risk_Dataset.csv')
df.drop('Household_ID', axis=1, inplace=True)

# 2. Define Features
ordinal_cols = ['Economic_Status', 'Living_Condition', 'Cybersecurity_Awareness', 'Phishing_Awareness', 
                'Internet_Usage_Frequency', 'Mobile_Money_Usage_Frequency', 'Education_Level']

ordinal_categories = [
    ['Very Poor', 'Poor', 'Average', 'Good', 'Very Good'], # Economic_Status
    ['Very Poor', 'Poor', 'Average', 'Good', 'Very Good'], # Living_Condition
    ['Low', 'Medium', 'High'], # Cybersecurity_Awareness
    ['Low', 'Medium', 'High'], # Phishing_Awareness
    ['Rarely', 'Weekly', 'Daily', 'Several times daily'], # Internet_Usage_Frequency
    ['Never', 'Monthly', 'Weekly', 'Daily'], # Mobile_Money_Usage_Frequency
    ['No Formal Education', 'Primary', 'Secondary', 'Diploma', 'Bachelor', 'Postgraduate', 'Other'] # Education_Level
]

nominal_cols = ['Occupation', 'Housing_Type']
binary_cols = ['Internet_Access', 'Password_Reuse', 'Public_WiFi_Usage', 'Two_Factor_Authentication', 'Previous_Cyber_Incident']
numeric_cols = ['Household_Size', 'Male_Members', 'Female_Members', 'Household_Head_Age', 'Monthly_Income_USD', 
                'Number_of_Rooms', 'Smartphone_Usage_Hours', 'Social_Media_Usage_Hours', 'Suspicious_Link_Clicks']
target_col = 'Cybersecurity_Risk_Level'

y = df[target_col] # Raw strings: 'Low', 'Medium', 'High'
X = df.drop(columns=[target_col])

# 3. Train/Val/Test Split (70/15/15)
X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.30, stratify=y, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=42)

# 4. Pipeline Creation
binary_categories = [['No', 'Yes']] * len(binary_cols)

preprocessor = ColumnTransformer(
    transformers=[
        ('ordinal', OrdinalEncoder(categories=ordinal_categories), ordinal_cols),
        ('nominal', OneHotEncoder(sparse_output=False, handle_unknown='ignore'), nominal_cols),
        ('binary', OrdinalEncoder(categories=binary_categories, handle_unknown='use_encoded_value', unknown_value=-1), binary_cols),
        ('passthrough', 'passthrough', numeric_cols)
    ])

pipeline = Pipeline([
    ('preprocessor', preprocessor),
    ('scaler', StandardScaler())
])

# 5. Fit Preprocessing
X_train_processed = pipeline.fit_transform(X_train)
X_val_processed = pipeline.transform(X_val)
X_test_processed = pipeline.transform(X_test)

# Extract feature names for explainability (ColumnTransformer concatenates features in order of definition)
onehot_features = pipeline.named_steps['preprocessor'].named_transformers_['nominal'].get_feature_names_out(nominal_cols)
feature_names = ordinal_cols + list(onehot_features) + binary_cols + numeric_cols

# 6. Model Training
model = RandomForestClassifier(n_estimators=200, class_weight='balanced', random_state=42)
model.fit(X_train_processed, y_train)

# 7. Evaluation with Approach B Thresholding
def evaluate_model(model, X_processed, y_true, split_name):
    y_pred_proba = model.predict_proba(X_processed)
    
    # Approach B: Lower threshold for 'High' to 0.25
    high_idx = list(model.classes_).index('High')
    y_pred = []
    for proba in y_pred_proba:
        if proba[high_idx] > 0.25:
            y_pred.append('High')
        else:
            y_pred.append(model.classes_[np.argmax(proba)])
            
    y_pred = np.array(y_pred)
    
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average='weighted')
    rec = recall_score(y_true, y_pred, average='weighted')
    f1 = f1_score(y_true, y_pred, average='weighted')
    
    # Calculate AUROC
    auroc = roc_auc_score(y_true, y_pred_proba, multi_class='ovr', average='weighted')
    
    print(f"--- {split_name} Evaluation ---")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    print(f"AUROC:     {auroc:.4f}")
    
    # Per-class metrics
    prec_cls = precision_score(y_true, y_pred, labels=['Low', 'Medium', 'High'], average=None)
    rec_cls = recall_score(y_true, y_pred, labels=['Low', 'Medium', 'High'], average=None)
    f1_cls = f1_score(y_true, y_pred, labels=['Low', 'Medium', 'High'], average=None)
    print("\nPer-class (Low, Medium, High):")
    print(f"Precision: {prec_cls}")
    print(f"Recall:    {rec_cls}")
    print(f"F1-Score:  {f1_cls}")
    print("Confusion Matrix:\n", confusion_matrix(y_true, y_pred, labels=['Low', 'Medium', 'High']))
    print("\n")
    
    return {
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "auroc": auroc,
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=['Low', 'Medium', 'High']).tolist(),
        "test_per_class": {
            "Low": {"precision": prec_cls[0], "recall": rec_cls[0], "f1": f1_cls[0]},
            "Medium": {"precision": prec_cls[1], "recall": rec_cls[1], "f1": f1_cls[1]},
            "High": {"precision": prec_cls[2], "recall": rec_cls[2], "f1": f1_cls[2]}
        }
    }

evaluate_model(model, X_train_processed, y_train, "Train")
evaluate_model(model, X_val_processed, y_val, "Validation")
test_metrics = evaluate_model(model, X_test_processed, y_test, "Test")

# Extract feature importances
importances = model.feature_importances_
importance_dict = dict(zip(feature_names, importances.tolist()))
test_metrics["feature_importances"] = importance_dict

# 8. Save Artifacts
joblib.dump(model, 'models/model.pkl')
joblib.dump(pipeline, 'models/pipeline.pkl')
joblib.dump(feature_names, 'models/feature_names.pkl')

with open('models/metrics.json', 'w') as f:
    json.dump(test_metrics, f)

print("Model, Pipeline, and artifacts saved successfully to models/ directory.")
