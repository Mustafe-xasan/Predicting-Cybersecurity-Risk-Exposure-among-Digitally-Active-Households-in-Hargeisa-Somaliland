import joblib, numpy as np, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score

pipeline = joblib.load('models/pipeline.pkl')
model = joblib.load('models/model.pkl')
df = pd.read_csv('data/Group4_Revised_Cybersecurity_Risk_Dataset.csv')
df = df.drop(columns=['Household_ID'])
X = df.drop(columns=['Cybersecurity_Risk_Level'])
y = df['Cybersecurity_Risk_Level']

X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=0.15, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.1765, random_state=42, stratify=y_temp)

X_test_proc = pipeline.transform(X_test)
y_proba = model.predict_proba(X_test_proc)
classes = model.classes_
high_idx = list(classes).index('High')

for threshold in [0.15, 0.18, 0.20, 0.22, 0.25]:
    y_pred = []
    for proba in y_proba:
        if proba[high_idx] > threshold:
            y_pred.append('High')
        else:
            y_pred.append(classes[np.argmax(proba)])
    high_prec = precision_score(y_test, y_pred, labels=['High'], average=None)[0]
    high_rec = recall_score(y_test, y_pred, labels=['High'], average=None)[0]
    high_f1 = f1_score(y_test, y_pred, labels=['High'], average=None)[0]
    acc = accuracy_score(y_test, y_pred)
    flagged = sum(1 for p in y_pred if p == 'High')
    print(f'Threshold {threshold:.2f} | Acc: {acc:.4f} | High P: {high_prec:.4f} | High R: {high_rec:.4f} | High F1: {high_f1:.4f} | Flagged as High: {flagged}')
