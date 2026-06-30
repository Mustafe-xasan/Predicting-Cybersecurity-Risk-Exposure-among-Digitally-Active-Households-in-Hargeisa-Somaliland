import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

# Load everything
pipeline = joblib.load('models/pipeline.pkl')
model = joblib.load('models/model.pkl')

df = pd.read_csv('data/Group4_Revised_Cybersecurity_Risk_Dataset.csv')
df = df.drop(columns=['Household_ID'])
X = df.drop(columns=['Cybersecurity_Risk_Level'])
y = df['Cybersecurity_Risk_Level']

# Reproduce the exact same split
X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.15, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.1765, random_state=42, stratify=y_temp)

X_test_processed = pipeline.transform(X_test)
y_proba = model.predict_proba(X_test_processed)

classes = model.classes_
high_idx = list(classes).index('High')

print('Classes:', classes)
print('Test set size:', len(y_test))
print('High-risk in test set:', (y_test == 'High').sum())
print()

# Check what threshold 0.15 actually does
print('=== WITH 0.15 THRESHOLD (current) ===')
y_pred_015 = []
for proba in y_proba:
    if proba[high_idx] > 0.15:
        y_pred_015.append('High')
    else:
        y_pred_015.append(classes[np.argmax(proba)])
print(classification_report(y_test, y_pred_015, digits=4))
print('Confusion matrix (rows=actual, cols=predicted):')
print('Labels:', list(classes))
print(confusion_matrix(y_test, y_pred_015, labels=classes))
print()

# Check default threshold for comparison
print('=== WITH DEFAULT THRESHOLD (original) ===')
y_pred_default = model.predict(X_test_processed)
print(classification_report(y_test, y_pred_default, digits=4))
print('Confusion matrix:')
print(confusion_matrix(y_test, y_pred_default, labels=classes))
print()

# Show what the 0.15 threshold actually flags
print('=== THRESHOLD IMPACT ===')
high_proba = y_proba[:, high_idx]
print(f'Households flagged as High with 0.15 threshold: {(high_proba > 0.15).sum()}')
print(f'Households flagged as High with default threshold: {(y_proba.argmax(axis=1) == high_idx).sum()}')
print(f'Actual High households in test set: {(y_test == "High").sum()}')
print()
print('High-risk probability distribution (actual High cases):')
actual_high_proba = high_proba[y_test == 'High']
print(f'  Min: {actual_high_proba.min():.4f}')
print(f'  Max: {actual_high_proba.max():.4f}')
print(f'  Mean: {actual_high_proba.mean():.4f}')
print(f'  Cases above 0.15: {(actual_high_proba > 0.15).sum()} of {len(actual_high_proba)}')
print()
print('High-risk probability distribution (actual Low/Medium cases):')
non_high_proba = high_proba[y_test != 'High']
print(f'  Cases above 0.15: {(non_high_proba > 0.15).sum()} of {len(non_high_proba)}')
print(f'  Mean: {non_high_proba.mean():.4f}')
