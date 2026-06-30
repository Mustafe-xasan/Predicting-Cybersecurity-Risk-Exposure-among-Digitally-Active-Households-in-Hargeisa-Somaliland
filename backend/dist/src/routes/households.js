"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const express_1 = require("express");
const households_1 = require("../controllers/households");
const router = (0, express_1.Router)();
router.post("/", households_1.createHousehold);
router.get("/", households_1.getHouseholds);
router.get("/history", households_1.getPredictionHistory);
exports.default = router;
