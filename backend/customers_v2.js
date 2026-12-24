const express = require("express");
const { Pool } = require("pg");

const router = express.Router();
const url = process.env.DATABASE_URL;
const pool = url ? new Pool({ connectionString: url }) : null;

router.get("/customers", async (req, res) => {
  if (!pool) return res.status(503).json({ error: "Database not configured" });

  const page = Number(req.query.page ?? 1);
  const limit = Number(req.query.limit ?? 20);
  const category = req.query.category ?? null;

  if (!Number.isInteger(page) || page < 1 || page > 10000 ||
      !Number.isInteger(limit) || limit < 1 || limit > 100) {
    return res.status(400).json({ error: "page must be 1-10000, limit 1-100" });
  }
  if (category !== null && !["Low", "Medium", "High"].includes(category)) {
    return res.status(400).json({ error: "category must be Low, Medium or High" });
  }

  try {
    const where = `WHERE model_version = '2.0'
      AND prediction_date = (SELECT max(prediction_date) FROM predictions
                             WHERE model_version = '2.0')
      AND ($1::text IS NULL OR category = $1)`;

    const count = await pool.query(
      `SELECT count(*)::int AS total FROM predictions ${where}`, [category]);
    const rows = await pool.query(
      `SELECT customer_id, probability, category, monetary::float8 AS monetary,
              priority, segment, action, why, reasons
       FROM predictions ${where}
       ORDER BY priority DESC, customer_id
       LIMIT $2 OFFSET $3`,
      [category, limit, (page - 1) * limit]);

    res.json({ page, limit, total: count.rows[0].total, customers: rows.rows });
  } catch (error) {
    console.error(error.message);
    res.status(503).json({ error: "Database unavailable" });
  }
});

module.exports = router;