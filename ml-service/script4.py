import pandas as pd
import numpy as np
import joblib
import warnings
warnings.filterwarnings('ignore')

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline

# Load data
df = pd.read_csv('data/Group4_Revised_Cybersecurity_Risk_Dataset.csv')
df = df.drop(columns=['Household_ID'])

X = df.drop(columns=['Cybersecurity_Risk_Level'])
y = df['Cybersecurity_Risk_Level']

# Load the preprocessing pipeline
encoders = joblib.load('models/encoders.pkl')
scaler = joblib.load('models/scaler.pkl')

# Apply preprocessing
X_processed = encoders.transform(X)
X_scaled = scaler.transform(X_processed)

# 5-fold cross validation
model = RandomForestClassifier(n_estimators=200, class_weight='balanced', random_state=42)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

acc_scores = cross_val_score(model, X_scaled, y, cv=cv, scoring='accuracy')
f1_scores = cross_val_score(model, X_scaled, y, cv=cv, scoring='f1_weighted')

print('5-Fold Cross Validation Results:')
print(f'Accuracy per fold: {[round(s,4) for s in acc_scores]}')
print(f'Mean Accuracy: {acc_scores.mean():.4f} (+/- {acc_scores.std():.4f})')
print(f'F1 per fold: {[round(s,4) for s in f1_scores]}')
print(f'Mean F1: {f1_scores.mean():.4f} (+/- {f1_scores.std():.4f})')
