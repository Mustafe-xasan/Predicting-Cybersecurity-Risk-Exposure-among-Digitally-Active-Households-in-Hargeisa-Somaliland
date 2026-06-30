import { Request, Response, NextFunction } from "express";
import jwt from "jsonwebtoken";

const JWT_SECRET = process.env.JWT_SECRET || "default_secret";

export interface AuthRequest extends Request {
  user?: {
    id: number;
    role: string;
  };
}

// 1. Authenticate (Read httpOnly cookie or Authorization header)
export const authenticate = (req: AuthRequest, res: Response, next: NextFunction): void => {
  try {
    let token = req.cookies.accessToken;

    if (!token && req.headers.authorization?.startsWith("Bearer ")) {
      token = req.headers.authorization.split(" ")[1];
    }

    if (!token) {
      res.status(401).json({ error: "Authentication required" });
      return;
    }

    const decoded = jwt.verify(token, JWT_SECRET) as { id: number; role: string };
    req.user = decoded;
    next();
  } catch (error) {
    res.status(401).json({ error: "Invalid or expired token" });
  }
};

// 2. Role-Based Access Control (RBAC)
export const authorize = (allowedRoles: string[]) => {
  return (req: AuthRequest, res: Response, next: NextFunction): void => {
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

// 3. Verify Ownership (Users can only modify their own data)
export const verifyOwnership = (req: AuthRequest, res: Response, next: NextFunction): void => {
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
