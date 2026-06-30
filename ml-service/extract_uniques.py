import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OrdinalEncoder, LabelEncoder, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_auc_score
import joblib
import json

# 1. Load Data
df = pd.read_csv('data/Group4_Revised_Cybersecurity_Risk_Dataset.csv')

# Drop Household_ID
df.drop('Household_ID', axis=1, inplace=True)

# Define columns
ordinal_cols = ['Economic_Status', 'Living_Condition', 'Cybersecurity_Awareness', 'Phishing_Awareness', 
                'Internet_Usage_Frequency', 'Mobile_Money_Usage_Frequency', 'Education_Level']

# The natural order for each ordinal column based on general knowledge
ordinal_categories = {
    'Economic_Status': ['Very Poor', 'Poor', 'Average', 'Good', 'Very Good'],
    'Living_Condition': ['Very Poor', 'Poor', 'Average', 'Good', 'Very Good'],
    'Cybersecurity_Awareness': ['Low', 'Medium', 'High'],
    'Phishing_Awareness': ['Low', 'Medium', 'High'],
    'Internet_Usage_Frequency': ['Rarely', 'Weekly', 'Daily', 'Several times daily'],
    'Mobile_Money_Usage_Frequency': ['Never', 'Monthly', 'Weekly', 'Daily'],
    'Education_Level': ['No Formal Education', 'Primary', 'Secondary', 'Diploma', 'Bachelor', 'Postgraduate', 'Other'] 
    # 'Other' might not be perfectly ordinal, but we place it at the end or handle specifically. 
    # Let's check unique values first.
}

# Wait, let's actually let OrdinalEncoder find the categories if we don't strictly enforce, but enforcing is better.
# To be safe and exact with the dataset's unique values, let's just fit OrdinalEncoder with auto categories and 
# then extract the exact categories to provide to the frontend.

nominal_cols = ['Occupation', 'Housing_Type']
binary_cols = ['Internet_Access', 'Password_Reuse', 'Public_WiFi_Usage', 'Two_Factor_Authentication', 'Previous_Cyber_Incident']
numeric_cols = ['Household_Size', 'Male_Members', 'Female_Members', 'Household_Head_Age', 'Monthly_Income_USD', 
                'Number_of_Rooms', 'Smartphone_Usage_Hours', 'Social_Media_Usage_Hours', 'Suspicious_Link_Clicks']
target_col = 'Cybersecurity_Risk_Level'

# Dictionaries to save encoders
encoders = {}

# Fit encoders
for col in binary_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    encoders[col] = le

# For ordinal, we want to specify categories if possible, but let's just use auto to ensure we don't miss values.
# Actually, the requirement says "Ordinal-encode ordered categorical variables in their natural order".
# I'll manually define the order for the ones I'm sure of, and let the rest be auto or check unique values first.
# For this script, I'll print the unique values to a file so I can verify them.
unique_values = {}
for col in df.select_dtypes(include=['object']).columns:
    unique_values[col] = df[col].unique().tolist()

with open('unique_values.json', 'w') as f:
    json.dump(unique_values, f, indent=4)

print("Unique values saved to unique_values.json. Please inspect them to create the exact Ordinal encoding mapping.")
