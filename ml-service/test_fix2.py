import pandas as pd
import numpy as np
import joblib
import warnings
warnings.filterwarnings('ignore')

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import label_binarize, LabelEncoder

df = pd.read_csv('data/Group4_Revised_Cybersecurity_Risk_Dataset.csv')
df = df.drop(columns=['Household_ID'])
X = df.drop(columns=['Cybersecurity_Risk_Level'])
y = df['Cybersecurity_Risk_Level']

# Label encode target to match current setup so we can test
le = LabelEncoder()
y_encoded = le.fit_transform(y)
# Let's see mapping:
mapping = dict(zip(le.classes_, range(len(le.classes_))))
print("Label Encoding Mapping:", mapping)
high_idx = mapping['High']

encoders = joblib.load('models/encoders.pkl')
scaler = joblib.load('models/scaler.pkl')

# Get transformers
ordinal_encoder = encoders['ordinal_encoder']
onehot_encoder = encoders['onehot_encoder']
ordinal_cols = encoders['ordinal_cols']
nominal_cols = encoders['nominal_cols']
binary_cols = encoders['binary_cols']
numeric_cols = encoders['numeric_cols']

# Manual transform since dict doesn't have .transform
df_tmp = df.copy()
for col in binary_cols:
    df_tmp[col] = df_tmp[col].map({'Yes': 1, 'No': 0})
df_tmp[ordinal_cols] = ordinal_encoder.transform(df_tmp[ordinal_cols])
nominal_encoded = onehot_encoder.transform(df_tmp[nominal_cols])
nominal_feature_names = onehot_encoder.get_feature_names_out(nominal_cols)
df_nominal = pd.DataFrame(nominal_encoded, columns=nominal_feature_names, index=df_tmp.index)
X_processed = pd.concat([df_tmp[numeric_cols], df_tmp[binary_cols], df_tmp[ordinal_cols], df_nominal], axis=1)

X_scaled = scaler.transform(X_processed)

X_temp, X_test, y_temp, y_test = train_test_split(X_scaled, y_encoded, test_size=0.15, random_state=42, stratify=y_encoded)
X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.1765, random_state=42, stratify=y_temp)

print("============= APPROACH A: Class Weight ==============")
# Assuming classes are High, Low, Medium as encoded by LE
class_weights_dict = {mapping['Low']: 1, mapping['Medium']: 2, mapping['High']: 10}
model_a = RandomForestClassifier(n_estimators=200, class_weight=class_weights_dict, random_state=42)
model_a.fit(X_train, y_train)
y_pred_a = model_a.predict(X_test)
print(classification_report(y_test, y_pred_a, target_names=le.classes_, digits=4))
print(confusion_matrix(y_test, y_pred_a))

print("\n============= APPROACH B: Lower Threshold ==============")
model_b = RandomForestClassifier(n_estimators=200, class_weight='balanced', random_state=42)
model_b.fit(X_train, y_train)
y_proba_b = model_b.predict_proba(X_test)
y_pred_b = []
for proba in y_proba_b:
    if proba[high_idx] > 0.15:
        y_pred_b.append(high_idx)
    else:
        y_pred_b.append(np.argmax(proba))
print(classification_report(y_test, y_pred_b, target_names=le.classes_, digits=4))
print(confusion_matrix(y_test, y_pred_b))

print("\n============= APPROACH C: Regularization ==============")
model_c = RandomForestClassifier(n_estimators=500, class_weight='balanced', max_depth=20, min_samples_leaf=1, random_state=42)
model_c.fit(X_train, y_train)
y_pred_c = model_c.predict(X_test)
print(classification_report(y_test, y_pred_c, target_names=le.classes_, digits=4))
print(confusion_matrix(y_test, y_pred_c))
