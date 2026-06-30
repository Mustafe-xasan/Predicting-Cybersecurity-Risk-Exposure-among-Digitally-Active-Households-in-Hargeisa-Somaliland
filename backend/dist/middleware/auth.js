"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.verifyOwnership = exports.authorize = exports.authenticate = void 0;
const jsonwebtoken_1 = __importDefault(require("jsonwebtoken"));
const JWT_SECRET = process.env.JWT_SECRET || "default_secret";
// 1. Authenticate (Read httpOnly cookie or Authorization header)
const authenticate = (req, res, next) => {
    try {
        let token = req.cookies.accessToken;
        if (!token && req.headers.authorization?.startsWith("Bearer ")) {
            token = req.headers.authorization.split(" ")[1];
        }
        if (!token) {
            res.status(401).json({ error: "Authentication required" });
            return;
        }
        const decoded = jsonwebtoken_1.default.verify(token, JWT_SECRET);
        req.user = decoded;
        next();
    }
    catch (error) {
        res.status(401).json({ error: "Invalid or expired token" });
    }
};
exports.authenticate = authenticate;
// 2. Role-Based Access Control (RBAC)
const authorize = (allowedRoles) => {
    return (req, res, next) => {
        if (!req.user) {
            res.status(401).json({ error: "Authentication required" });
            return;
        }
        if (!allowedRoles.includes(req.user.role)) {
            res.status(403).json({ error: "Forbidden: Insufficient permissions" });
            return;
        }
        next();
    };
};
exports.authorize = authorize;
// 3. Verify Ownership (Users can only modify their own data)
const verifyOwnership = (req, res, next) => {
    const resourceId = parseInt(req.params.id || req.params.userId, 10);
    if (!req.user) {
        res.status(401).json({ error: "Authentication required" });
        return;
    }
    // Admins bypass ownership checks
    if (req.user.role === "ADMIN") {
        next();
        return;
    }
    if (req.user.id !== resourceId) {
        res.status(403).json({ error: "Forbidden: You do not own this resource" });
        return;
    }
    next();
};
exports.verifyOwnership = verifyOwnership;
