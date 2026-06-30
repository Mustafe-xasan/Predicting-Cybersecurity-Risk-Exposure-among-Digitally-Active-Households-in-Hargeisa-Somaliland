import pandas as pd
import numpy as np
import joblib
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import label_binarize

df = pd.read_csv('data/Group4_Revised_Cybersecurity_Risk_Dataset.csv')
df = df.drop(columns=['Household_ID'])
X = df.drop(columns=['Cybersecurity_Risk_Level'])
y = df['Cybersecurity_Risk_Level']

encoders = joblib.load('models/encoders.pkl')
scaler = joblib.load('models/scaler.pkl')
model = joblib.load('models/model.pkl')

X_processed = encoders.transform(X)
X_scaled = scaler.transform(X_processed)

X_temp, X_test, y_temp, y_test = train_test_split(X_scaled, y, test_size=0.15, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.1765, random_state=42, stratify=y_temp)

y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)

print('=== FULL CLASSIFICATION REPORT (TEST SET) ===')
print(classification_report(y_test, y_pred, digits=4))

print('=== CONFUSION MATRIX ===')
print('Classes:', model.classes_)
print(confusion_matrix(y_test, y_pred, labels=model.classes_))

classes = model.classes_
y_test_bin = label_binarize(y_test, classes=classes)
print()
print('=== AUROC PER CLASS ===')
for i, cls in enumerate(classes):
    auc = roc_auc_score(y_test_bin[:, i], y_proba[:, i])
    print(f'  {cls}: {auc:.4f}')
print(f'  Weighted avg: {roc_auc_score(y_test_bin, y_proba, multi_class="ovr", average="weighted"):.4f}')

print()
print('=== HIGH-RISK CLASS DEEP DIVE ===')
high_idx = list(model.classes_).index(2)
high_mask = y_test == 'High'
print(f'Total High-risk in test set: {high_mask.sum()}')
print(f'Correctly predicted High: {((y_pred == 2) & (y_test == "High")).sum()}')
print(f'High predicted as Medium: {((y_pred == 1) & (y_test == "High")).sum()}')
print(f'High predicted as Low: {((y_pred == 0) & (y_test == "High")).sum()}')
print(f'High-risk probability scores for actual High cases (mean): {y_proba[high_mask, high_idx].mean():.4f}')
