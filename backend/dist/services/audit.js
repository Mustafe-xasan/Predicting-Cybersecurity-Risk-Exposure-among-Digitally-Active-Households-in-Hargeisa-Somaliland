"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.logAudit = void 0;
const client_1 = require("@prisma/client");
const prisma = new client_1.PrismaClient();
const logAudit = async (action, userId, details = null) => {
    try {
        await prisma.auditLog.create({
            data: {
                action,
                userId,
                details,
            },
        });
    }
    catch (error) {
        console.error("Failed to write audit log:", error);
    }
};
exports.logAudit = logAudit;
