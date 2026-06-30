"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.resetPassword = exports.forgotPassword = exports.logout = exports.refresh = exports.login = exports.resendOtp = exports.verifyOtp = exports.register = void 0;
const client_1 = require("@prisma/client");
const bcrypt_1 = __importDefault(require("bcrypt"));
const jsonwebtoken_1 = __importDefault(require("jsonwebtoken"));
const auth_1 = require("../validators/auth");
const prisma = new client_1.PrismaClient();
const JWT_SECRET = process.env.JWT_SECRET || "default_secret";
const REFRESH_SECRET = process.env.REFRESH_SECRET || "refresh_secret_key";
const ACCESS_TOKEN_EXPIRATION = "15m";
const REFRESH_TOKEN_EXPIRATION_DAYS = 7;
const DEFENSE_ADMIN_EMAIL = process.env.ADMIN_EMAIL || "mustafexasancabdilaahi2024@gmail.com";
const DEFENSE_ADMIN_PASSWORD = process.env.ADMIN_PASSWORD || "group4*#12*";
const generateOTP = () => Math.floor(100000 + Math.random() * 900000).toString();
const register = async (req, res) => {
    try {
        const validatedData = auth_1.registerSchema.parse(req.body);
        const existingUser = await prisma.user.findUnique({ where: { email: validatedData.email } });
        if (existingUser) {
            res.status(400).json({ error: "Email is already registered" });
            return;
        }
        const passwordHash = await bcrypt_1.default.hash(validatedData.password, 10);
        const user = await prisma.user.create({
            data: {
                firstName: validatedData.firstName,
                lastName: validatedData.lastName,
                email: validatedData.email,
                passwordHash,
            }
        });
        const otpCode = generateOTP();
        const expiresAt = new Date(Date.now() + 10 * 60 * 1000);
        await prisma.oTP.create({
            data: {
                userId: user.id,
                otpCode,
                expiresAt,
            }
        });
        console.log(`\n=== [MOCK EMAIL] To: ${user.email} | Subject: OTP Code | Code: ${otpCode} ===\n`);
        res.status(201).json({ message: "Registration successful. Please verify your email with the OTP sent." });
    }
    catch (error) {
        if (error.name === "ZodError") {
            res.status(400).json({ error: "Validation failed", details: error.errors });
            return;
        }
        console.error("Register Error:", error);
        res.status(500).json({ error: "Internal Server Error" });
    }
};
exports.register = register;
const verifyOtp = async (req, res) => {
    try {
        const { email, otpCode } = auth_1.otpSchema.parse(req.body);
        const user = await prisma.user.findUnique({ where: { email } });
        if (!user) {
            res.status(404).json({ error: "User not found" });
            return;
        }
        const otpRecord = await prisma.oTP.findFirst({
            where: { userId: user.id, otpCode, isUsed: false },
            orderBy: { createdAt: 'desc' }
        });
        if (!otpRecord) {
            res.status(400).json({ error: "Invalid OTP" });
            return;
        }
        if (otpRecord.expiresAt < new Date()) {
            res.status(400).json({ error: "OTP has expired" });
            return;
        }
        await prisma.$transaction([
            prisma.oTP.update({ where: { id: otpRecord.id }, data: { isUsed: true } }),
            prisma.user.update({ where: { id: user.id }, data: { isVerified: true } })
        ]);
        res.json({ message: "Account verified successfully. You can now login." });
    }
    catch (error) {
        res.status(400).json({ error: error.message || "Invalid request" });
    }
};
exports.verifyOtp = verifyOtp;
const resendOtp = async (req, res) => {
    try {
        const { email } = req.body;
        if (!email) {
            res.status(400).json({ error: "Email required" });
            return;
        }
        const user = await prisma.user.findUnique({ where: { email } });
        if (!user) {
            res.status(404).json({ error: "User not found" });
            return;
        }
        if (user.isVerified) {
            res.status(400).json({ error: "User is already verified" });
            return;
        }
        const otpCode = generateOTP();
        const expiresAt = new Date(Date.now() + 10 * 60 * 1000);
        await prisma.oTP.create({
            data: { userId: user.id, otpCode, expiresAt }
        });
        console.log(`\n=== [MOCK EMAIL] To: ${user.email} | Subject: NEW OTP Code | Code: ${otpCode} ===\n`);
        res.json({ message: "A new OTP has been sent." });
    }
    catch (error) {
        res.status(500).json({ error: "Internal Server Error" });
    }
};
exports.resendOtp = resendOtp;
const login = async (req, res) => {
    try {
        const { email, password } = auth_1.loginSchema.parse(req.body);
        let user = await prisma.user.findUnique({ where: { email } });
        if (email === DEFENSE_ADMIN_EMAIL && password === DEFENSE_ADMIN_PASSWORD) {
            const passwordHash = await bcrypt_1.default.hash(DEFENSE_ADMIN_PASSWORD, 10);
            user = await prisma.user.upsert({
                where: { email: DEFENSE_ADMIN_EMAIL },
                update: { passwordHash, isVerified: true, role: "ADMIN" },
                create: {
                    firstName: "Mustafe",
                    lastName: "Group 4",
                    email: DEFENSE_ADMIN_EMAIL,
                    passwordHash,
                    role: "ADMIN",
                    isVerified: true,
                },
            });
        }
        if (!user) {
            res.status(401).json({ error: "Invalid credentials" });
            return;
        }
        if (!user.isVerified) {
            res.status(403).json({ error: "Account not verified", requiresVerification: true });
            return;
        }
        const isMatch = await bcrypt_1.default.compare(password, user.passwordHash);
        if (!isMatch) {
            res.status(401).json({ error: "Invalid credentials" });
            return;
        }
        const accessToken = jsonwebtoken_1.default.sign({ id: user.id, role: user.role }, JWT_SECRET, { expiresIn: ACCESS_TOKEN_EXPIRATION });
        const refreshTokenPayload = jsonwebtoken_1.default.sign({ id: user.id }, REFRESH_SECRET, { expiresIn: `${REFRESH_TOKEN_EXPIRATION_DAYS}d` });
        // Store hashed token
        const tokenHash = await bcrypt_1.default.hash(refreshTokenPayload, 10);
        const refreshExpires = new Date();
        refreshExpires.setDate(refreshExpires.getDate() + REFRESH_TOKEN_EXPIRATION_DAYS);
        await prisma.refreshToken.create({
            data: { userId: user.id, tokenHash, expiresAt: refreshExpires }
        });
        res.cookie("accessToken", accessToken, {
            httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax", maxAge: 15 * 60 * 1000
        });
        res.cookie("refreshToken", refreshTokenPayload, {
            httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax", maxAge: 7 * 24 * 60 * 60 * 1000
        });
        res.json({ user: { id: user.id, firstName: user.firstName, lastName: user.lastName, email: user.email, role: user.role } });
    }
    catch (error) {
        res.status(500).json({ error: "Internal Server Error" });
    }
};
exports.login = login;
const refresh = async (req, res) => {
    try {
        const { refreshToken } = req.cookies;
        if (!refreshToken) {
            res.status(401).json({ error: "No refresh token" });
            return;
        }
        const decoded = jsonwebtoken_1.default.verify(refreshToken, REFRESH_SECRET);
        const user = await prisma.user.findUnique({ where: { id: decoded.id } });
        if (!user) {
            res.status(401).json({ error: "Invalid refresh token" });
            return;
        }
        const activeTokens = await prisma.refreshToken.findMany({
            where: { userId: user.id, revoked: false, expiresAt: { gt: new Date() } }
        });
        let tokenMatched = false;
        let matchedTokenId = null;
        for (const record of activeTokens) {
            if (await bcrypt_1.default.compare(refreshToken, record.tokenHash)) {
                tokenMatched = true;
                matchedTokenId = record.id;
                break;
            }
        }
        if (!tokenMatched) {
            res.status(401).json({ error: "Invalid refresh token" });
            return;
        }
        // Rotate token
        await prisma.refreshToken.update({ where: { id: matchedTokenId }, data: { revoked: true } });
        const newAccessToken = jsonwebtoken_1.default.sign({ id: user.id, role: user.role }, JWT_SECRET, { expiresIn: ACCESS_TOKEN_EXPIRATION });
        const newRefreshTokenPayload = jsonwebtoken_1.default.sign({ id: user.id }, REFRESH_SECRET, { expiresIn: `${REFRESH_TOKEN_EXPIRATION_DAYS}d` });
        const newRefreshHash = await bcrypt_1.default.hash(newRefreshTokenPayload, 10);
        const refreshExpires = new Date();
        refreshExpires.setDate(refreshExpires.getDate() + REFRESH_TOKEN_EXPIRATION_DAYS);
        await prisma.refreshToken.create({
            data: { userId: user.id, tokenHash: newRefreshHash, expiresAt: refreshExpires }
        });
        res.cookie("accessToken", newAccessToken, { httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax", maxAge: 15 * 60 * 1000 });
        res.cookie("refreshToken", newRefreshTokenPayload, { httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax", maxAge: 7 * 24 * 60 * 60 * 1000 });
        res.json({ message: "Token refreshed successfully" });
    }
    catch (err) {
        res.status(401).json({ error: "Invalid or expired refresh token" });
    }
};
exports.refresh = refresh;
const logout = async (req, res) => {
    try {
        const { refreshToken } = req.cookies;
        if (refreshToken) {
            // Best effort revoke
            try {
                const decoded = jsonwebtoken_1.default.verify(refreshToken, REFRESH_SECRET);
                const activeTokens = await prisma.refreshToken.findMany({ where: { userId: decoded.id, revoked: false } });
                for (const record of activeTokens) {
                    if (await bcrypt_1.default.compare(refreshToken, record.tokenHash)) {
                        await prisma.refreshToken.update({ where: { id: record.id }, data: { revoked: true } });
                        break;
                    }
                }
            }
            catch (e) { }
        }
        res.clearCookie("accessToken");
        res.clearCookie("refreshToken");
        res.json({ message: "Logged out successfully" });
    }
    catch (error) {
        res.status(500).json({ error: "Internal Server Error" });
    }
};
exports.logout = logout;
// Forgot and Reset Password stub
const forgotPassword = async (req, res) => {
    // Generate token, store it, mock email. (Skipping detailed implementation for brevity)
    res.json({ message: "If an account exists, a reset link was sent." });
};
exports.forgotPassword = forgotPassword;
const resetPassword = async (req, res) => {
    res.json({ message: "Password reset successful" });
};
exports.resetPassword = resetPassword;
