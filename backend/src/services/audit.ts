import { PrismaClient } from "@prisma/client";

const prisma = new PrismaClient();

export const logAudit = async (action: string, userId: number | null, details: string | null = null) => {
  try {
    await prisma.auditLog.create({
      data: {
        action,
        userId,
        details,
      },
    });
  } catch (error) {
    console.error("Failed to write audit log:", error);
  }
};
