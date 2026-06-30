"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.getPredictionHistory = exports.getHouseholds = exports.createHousehold = void 0;
const client_1 = require("@prisma/client");
const mlClient_1 = require("../services/mlClient");
const household_1 = require("../validators/household");
const prisma = new client_1.PrismaClient();
const createHousehold = async (req, res) => {
    try {
        // 1. Validate request body with Zod
        const validationResult = household_1.householdSchema.safeParse(req.body);
        if (!validationResult.success) {
            res.status(400).json({
                error: "Validation Error",
                details: validationResult.error.format()
            });
            return;
        }
        const data = validationResult.data;
        // 2. Send to ML Service for Prediction
        // If this fails, an exception is thrown and caught below. We will NOT save the household.
        const predictionResult = await (0, mlClient_1.predictRisk)(data);
        // 3. Save to Database (Only reached if ML service succeeds)
        const household = await prisma.household.create({
            data: {
                ...data,
                // submittedById: req.user?.id // To be implemented with auth middleware
            }
        });
        const prediction = await prisma.prediction.create({
            data: {
                householdId: household.id,
                predictedRiskLevel: predictionResult.riskLevel,
                probabilityLow: predictionResult.probabilities.Low,
                probabilityMedium: predictionResult.probabilities.Medium,
                probabilityHigh: predictionResult.probabilities.High,
            }
        });
        res.status(201).json({
            message: "Household submitted and risk predicted successfully",
            household,
            prediction: {
                ...prediction,
                explanations: predictionResult.explanations
            }
        });
    }
    catch (error) {
        console.error("Error creating household:", error);
        // This catches ML service errors as well as DB errors
        res.status(500).json({ error: "Internal Server Error", details: error.message });
    }
};
exports.createHousehold = createHousehold;
const getHouseholds = async (req, res) => {
    try {
        const households = await prisma.household.findMany({
            include: { prediction: true },
            orderBy: { createdAt: "desc" },
            take: 100
        });
        res.json(households);
    }
    catch (error) {
        res.status(500).json({ error: "Internal Server Error" });
    }
};
exports.getHouseholds = getHouseholds;
const getPredictionHistory = async (req, res) => {
    try {
        const history = await prisma.prediction.findMany({
            include: { household: true },
            orderBy: { createdAt: "desc" },
        });
        res.json(history);
    }
    catch (error) {
        res.status(500).json({ error: "Internal Server Error" });
    }
};
exports.getPredictionHistory = getPredictionHistory;
