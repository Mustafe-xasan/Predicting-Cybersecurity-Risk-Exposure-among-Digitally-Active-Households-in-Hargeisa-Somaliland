import pandas as pd
import numpy as np
import joblib
import warnings
warnings.filterwarnings('ignore')

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, recall_score

df = pd.read_csv('data/Group4_Revised_Cybersecurity_Risk_Dataset.csv')
df = df.drop(columns=['Household_ID'])
X = df.drop(columns=['Cybersecurity_Risk_Level'])
y = df['Cybersecurity_Risk_Level']

encoders = joblib.load('models/encoders.pkl')
scaler = joblib.load('models/scaler.pkl')

X_processed = encoders.transform(X)
X_scaled = scaler.transform(X_processed)

X_temp, X_test, y_temp, y_test = train_test_split(X_scaled, y, test_size=0.15, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.1765, random_state=42, stratify=y_temp)

configs = [
    {'n_estimators': 200, 'class_weight': 'balanced', 'max_depth': None, 'label': 'Current (baseline)'},
    {'n_estimators': 300, 'class_weight': 'balanced', 'max_depth': None, 'label': '300 trees'},
    {'n_estimators': 200, 'class_weight': 'balanced', 'max_depth': 20, 'label': 'Max depth 20'},
    {'n_estimators': 200, 'class_weight': 'balanced', 'max_depth': 15, 'label': 'Max depth 15'},
    {'n_estimators': 200, 'class_weight': 'balanced', 'min_samples_leaf': 2, 'max_depth': None, 'label': 'Min leaf 2'},
    {'n_estimators': 200, 'class_weight': 'balanced', 'min_samples_leaf': 4, 'max_depth': None, 'label': 'Min leaf 4'},
    {'n_estimators': 500, 'class_weight': 'balanced', 'max_depth': 20, 'min_samples_leaf': 2, 'label': 'Combined best guess'},
]

print(f"{'Config':<30} {'Test Acc':>10} {'Test F1':>10} {'High Recall':>12}")
print('-'*65)
for cfg in configs:
    label = cfg.pop('label')
    m = RandomForestClassifier(random_state=42, **cfg)
    m.fit(X_train, y_train)
    y_pred = m.predict(X_test)
    # y_pred will be string labels like "High", "Low", "Medium"
    acc = (y_pred == y_test).mean()
    f1 = f1_score(y_test, y_pred, average='weighted')
    high_recall = recall_score(y_test, y_pred, labels=['High'], average=None)[0]
    print(f'{label:<30} {acc:>10.4f} {f1:>10.4f} {high_recall:>12.4f}')
    cfg['label'] = label
