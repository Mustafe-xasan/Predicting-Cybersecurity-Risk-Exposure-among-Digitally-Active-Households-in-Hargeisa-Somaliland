import { Router } from "express";
import { getAnalytics, getCsvReport } from "../controllers/analytics";
import { authenticate, requireRole } from "../middleware/role";

const router = Router();

// Protect these routes to ensure only authenticated users (admin/researcher) can access
router.use(authenticate);

router.get("/", getAnalytics);
router.get("/reports/csv", requireRole(["admin", "researcher"]), getCsvReport);

export default router;
