"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.getCsvReport = exports.getAnalytics = void 0;
const client_1 = require("@prisma/client");
const audit_1 = require("../services/audit");
const prisma = new client_1.PrismaClient();
const getAnalytics = async (req, res) => {
    try {
        const totalAssessments = await prisma.household.count();
        const predictions = await prisma.prediction.findMany();
        let highRisk = 0;
        let mediumRisk = 0;
        let lowRisk = 0;
        predictions.forEach((p) => {
            if (p.predictedRiskLevel === "High")
                highRisk++;
            else if (p.predictedRiskLevel === "Medium")
                mediumRisk++;
            else if (p.predictedRiskLevel === "Low")
                lowRisk++;
        });
        // We can also fetch trends grouped by month, but keeping it simple for now
        res.json({
            totalAssessments,
            highRisk,
            mediumRisk,
            lowRisk
        });
    }
    catch (error) {
        console.error("Analytics error:", error);
        res.status(500).json({ error: "Failed to fetch analytics" });
    }
};
exports.getAnalytics = getAnalytics;
const getCsvReport = async (req, res) => {
    try {
        const households = await prisma.household.findMany({
            include: { prediction: true }
        });
        if (households.length === 0) {
            res.status(404).send("No data available");
            return;
        }
        // Build simple CSV
        let csv = "ID,Household_Size,Internet_Access,Predicted_Risk\n";
        households.forEach(h => {
            csv += `${h.id},${h.Household_Size},${h.Internet_Access},${h.prediction?.predictedRiskLevel || "N/A"}\n`;
        });
        res.header('Content-Type', 'text/csv');
        res.attachment('report.csv');
        res.send(csv);
        // @ts-ignore - Assuming req.user is set by auth middleware
        (0, audit_1.logAudit)("Generated CSV Report", req.user?.id);
    }
    catch (error) {
        console.error("CSV generation error:", error);
        res.status(500).json({ error: "Failed to generate CSV" });
    }
};
exports.getCsvReport = getCsvReport;
