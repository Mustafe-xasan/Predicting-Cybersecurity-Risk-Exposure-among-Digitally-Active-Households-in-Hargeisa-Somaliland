import { Router } from "express";
import { register, login, refresh, verifyOtp, resendOtp, logout, forgotPassword, resetPassword } from "../controllers/auth";

const router = Router();

router.post("/register", register);
router.post("/verify-otp", verifyOtp);
router.post("/resend-otp", resendOtp);
router.post("/login", login);
router.post("/refresh", refresh);
router.post("/logout", logout);
router.post("/forgot-password", forgotPassword);
router.post("/reset-password", resetPassword);

export default router;
