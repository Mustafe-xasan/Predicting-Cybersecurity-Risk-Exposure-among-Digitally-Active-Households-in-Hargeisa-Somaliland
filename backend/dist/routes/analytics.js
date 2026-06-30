"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const express_1 = require("express");
const analytics_1 = require("../controllers/analytics");
const role_1 = require("../middleware/role");
const router = (0, express_1.Router)();
// Protect these routes to ensure only authenticated users (admin/researcher) can access
router.use(role_1.authenticate);
router.get("/", analytics_1.getAnalytics);
router.get("/reports/csv", (0, role_1.requireRole)(["admin", "researcher"]), analytics_1.getCsvReport);
exports.default = router;
