"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
const client_1 = require("@prisma/client");
const bcrypt_1 = __importDefault(require("bcrypt"));
require("dotenv/config");
const prisma = new client_1.PrismaClient();
async function main() {
    const adminEmail = process.env.ADMIN_EMAIL || "mustafexasancabdilaahi2024@gmail.com";
    const adminPassword = process.env.ADMIN_PASSWORD || "group4*#12*";
    console.log(`Seeding admin user: ${adminEmail}`);
    const existingAdmin = await prisma.user.findUnique({
        where: { email: adminEmail }
    });
    const passwordHash = await bcrypt_1.default.hash(adminPassword, 10);
    if (!existingAdmin) {
        await prisma.user.create({
            data: {
                firstName: "Mustafe",
                lastName: "Group 4",
                email: adminEmail,
                passwordHash,
                role: "ADMIN",
                isVerified: true,
            }
        });
        console.log("Admin user created.");
    }
    else {
        await prisma.user.update({
            where: { email: adminEmail },
            data: { passwordHash, role: "ADMIN", isVerified: true }
        });
        console.log("Admin user updated.");
    }
}
main()
    .catch((e) => {
    console.error(e);
    process.exit(1);
})
    .finally(async () => {
    await prisma.$disconnect();
});
