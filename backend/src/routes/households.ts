import { Router } from "express";
import { createHousehold, getHouseholds, getPredictionHistory } from "../controllers/households";

const router = Router();

router.post("/", createHousehold);
router.get("/", getHouseholds);
router.get("/history", getPredictionHistory);

export default router;
