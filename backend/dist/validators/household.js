"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.householdSchema = void 0;
const zod_1 = require("zod");
exports.householdSchema = zod_1.z.object({
    Household_Size: zod_1.z.number().positive(),
    Male_Members: zod_1.z.number().min(0),
    Female_Members: zod_1.z.number().min(0),
    Household_Head_Age: zod_1.z.number().positive(),
    Education_Level: zod_1.z.enum([
        "Other", "No Formal Education", "Diploma", "Postgraduate", "Bachelor", "Secondary", "Primary"
    ]),
    Occupation: zod_1.z.enum([
        "Self-Employed", "Private Employee", "Business Owner", "Student", "Housewife", "Government Employee", "Unemployed"
    ]),
    Monthly_Income_USD: zod_1.z.number().min(0),
    Housing_Type: zod_1.z.enum([
        "Permanent House", "Semi-Permanent House", "Apartment", "Temporary Shelter"
    ]),
    Number_of_Rooms: zod_1.z.number().positive(),
    Economic_Status: zod_1.z.enum([
        "Average", "Good", "Poor", "Very Good", "Very Poor"
    ]),
    Living_Condition: zod_1.z.enum([
        "Good", "Average", "Very Good", "Poor", "Very Poor"
    ]),
    Internet_Access: zod_1.z.enum(["Yes", "No"]),
    Internet_Usage_Frequency: zod_1.z.enum([
        "Rarely", "Several times daily", "Weekly", "Daily"
    ]),
    Cybersecurity_Awareness: zod_1.z.enum(["High", "Medium", "Low"]),
    Smartphone_Usage_Hours: zod_1.z.number().min(0),
    Social_Media_Usage_Hours: zod_1.z.number().min(0),
    Mobile_Money_Usage_Frequency: zod_1.z.enum([
        "Monthly", "Weekly", "Never", "Daily"
    ]),
    Password_Reuse: zod_1.z.enum(["Yes", "No"]),
    Public_WiFi_Usage: zod_1.z.enum(["Yes", "No"]),
    Suspicious_Link_Clicks: zod_1.z.number().int().min(0),
    Two_Factor_Authentication: zod_1.z.enum(["Yes", "No"]),
    Previous_Cyber_Incident: zod_1.z.enum(["Yes", "No"]),
    Phishing_Awareness: zod_1.z.enum(["High", "Medium", "Low"])
});
