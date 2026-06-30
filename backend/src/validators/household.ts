import { z } from "zod";

export const householdSchema = z.object({
  Household_Size: z.number().positive(),
  Male_Members: z.number().min(0),
  Female_Members: z.number().min(0),
  Household_Head_Age: z.number().positive(),
  Education_Level: z.enum([
    "Other", "No Formal Education", "Diploma", "Postgraduate", "Bachelor", "Secondary", "Primary"
  ]),
  Occupation: z.enum([
    "Self-Employed", "Private Employee", "Business Owner", "Student", "Housewife", "Government Employee", "Unemployed"
  ]),
  Monthly_Income_USD: z.number().min(0),
  Housing_Type: z.enum([
    "Permanent House", "Semi-Permanent House", "Apartment", "Temporary Shelter"
  ]),
  Number_of_Rooms: z.number().positive(),
  Economic_Status: z.enum([
    "Average", "Good", "Poor", "Very Good", "Very Poor"
  ]),
  Living_Condition: z.enum([
    "Good", "Average", "Very Good", "Poor", "Very Poor"
  ]),
  Internet_Access: z.enum(["Yes", "No"]),
  Internet_Usage_Frequency: z.enum([
    "Rarely", "Several times daily", "Weekly", "Daily"
  ]),
  Cybersecurity_Awareness: z.enum(["High", "Medium", "Low"]),
  Smartphone_Usage_Hours: z.number().min(0),
  Social_Media_Usage_Hours: z.number().min(0),
  Mobile_Money_Usage_Frequency: z.enum([
    "Monthly", "Weekly", "Never", "Daily"
  ]),
  Password_Reuse: z.enum(["Yes", "No"]),
  Public_WiFi_Usage: z.enum(["Yes", "No"]),
  Suspicious_Link_Clicks: z.number().int().min(0),
  Two_Factor_Authentication: z.enum(["Yes", "No"]),
  Previous_Cyber_Incident: z.enum(["Yes", "No"]),
  Phishing_Awareness: z.enum(["High", "Medium", "Low"])
});

export type HouseholdInput = z.infer<typeof householdSchema>;
