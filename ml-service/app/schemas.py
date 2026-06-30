from pydantic import BaseModel, Field

class HouseholdInput(BaseModel):
    Household_Size: float
    Male_Members: float
    Female_Members: float
    Household_Head_Age: float
    Education_Level: str
    Occupation: str
    Monthly_Income_USD: float
    Housing_Type: str
    Number_of_Rooms: float
    Economic_Status: str
    Living_Condition: str
    Internet_Access: str
    Internet_Usage_Frequency: str
    Cybersecurity_Awareness: str
    Smartphone_Usage_Hours: float
    Social_Media_Usage_Hours: float
    Mobile_Money_Usage_Frequency: str
    Password_Reuse: str
    Public_WiFi_Usage: str
    Suspicious_Link_Clicks: float
    Two_Factor_Authentication: str
    Previous_Cyber_Incident: str
    Phishing_Awareness: str

class Probabilities(BaseModel):
    Low: float
    Medium: float
    High: float

class PredictionResponse(BaseModel):
    riskLevel: str
    probabilities: Probabilities
