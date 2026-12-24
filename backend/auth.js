const express = require("express");
const bcrypt = require("bcryptjs");
const jwt = require("jsonwebtoken");
const { Pool } = require("pg");

const router = express.Router();
const url = process.env.DATABASE_URL;
const secret = process.env.JWT_SECRET;
const pool = url ? new Pool({ connectionString: url }) : null;

router.post("/login", async (req, res) => {
  if (!pool || !secret) return res.status(503).json({ error: "Login not configured" });

  const { email, password } = req.body ?? {};
  if (typeof email !== "string" || typeof password !== "string") {
    return res.status(400).json({ error: "email and password are required" });
  }

  try {
    const result = await pool.query(
      "SELECT id, password_hash FROM users WHERE email = $1", [email.toLowerCase()]);
    const user = result.rows[0];
    // Same message for a wrong email and a wrong password
    if (!user || !(await bcrypt.compare(password, user.password_hash))) {
      return res.status(401).json({ error: "Invalid email or password" });
    }
    const token = jwt.sign({ sub: String(user.id) }, secret, { expiresIn: "1h" });
    res.json({ token });
  } catch (error) {
    console.error(error.message);
    res.status(503).json({ error: "Database unavailable" });
  }
});

function requireAuth(req, res, next) {
  if (!secret) return res.status(503).json({ error: "Login not configured" });

  const [type, token] = (req.headers.authorization ?? "").split(" ");
  if (type !== "Bearer" || !token) {
    return res.status(401).json({ error: "Login required" });
  }
  try {
    req.user = jwt.verify(token, secret, { algorithms: ["HS256"] });
    next();
  } catch {
    res.status(401).json({ error: "Invalid or expired token" });
  }
}

module.exports = { router, requireAuth };