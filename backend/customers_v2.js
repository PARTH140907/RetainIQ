const path = require("path");
const express = require("express");
const { Pool } = require("pg");

const router = express.Router();
const url = process.env.DATABASE_URL;
const pool = url ? new Pool({ connectionString: url }) : null;

const COLUMNS = `customer_id, probability, category, monetary::float8 AS monetary,
  priority, segment, action, why, reasons`;
// $1 is the risk category, $2 the customer ID; NULL means "no filter"
const WHERE = `WHERE model_version = '2.0'
  AND prediction_date = (SELECT max(prediction_date) FROM predictions
                         WHERE model_version = '2.0')
  AND ($1::text IS NULL OR category = $1)
  AND ($2::int IS NULL OR customer_id = $2)`;

// Check the filters once, for both routes
function filters(req, res, next) {
  if (!pool) return res.status(503).json({ error: "Database not configured" });
  const category = req.query.category ?? null;
  const id = req.query.id ?? null;
  if (category !== null && !["Low", "Medium", "High"].includes(category)) {
    return res.status(400).json({ error: "category must be Low, Medium or High" });
  }
  if (id !== null && !/^\d{1,9}$/.test(id)) {
    return res.status(400).json({ error: "Customer ID must be a number" });
  }
  req.filters = [category, id];
  next();
}

router.get("/customers", filters, async (req, res) => {
  const page = Number(req.query.page ?? 1);
  const limit = Number(req.query.limit ?? 20);
  if (!Number.isInteger(page) || page < 1 || page > 10000 ||
      !Number.isInteger(limit) || limit < 1 || limit > 100) {
    return res.status(400).json({ error: "page must be 1-10000, limit 1-100" });
  }
  try {
    const count = await pool.query(
      `SELECT count(*)::int AS total FROM predictions ${WHERE}`, req.filters);
    const rows = await pool.query(
      `SELECT ${COLUMNS} FROM predictions ${WHERE}
       ORDER BY priority DESC, customer_id LIMIT $3 OFFSET $4`,
      [...req.filters, limit, (page - 1) * limit]);
    res.json({ page, limit, total: count.rows[0].total, customers: rows.rows });
  } catch (error) {
    console.error(error.message);
    res.status(503).json({ error: "Database unavailable" });
  }
});

// Every matching customer as a CSV file, not just the current page
router.get("/export", filters, async (req, res) => {
  try {
    const result = await pool.query(
      `SELECT ${COLUMNS} FROM predictions ${WHERE}
       ORDER BY priority DESC, customer_id`, req.filters);
    const keys = ["customer_id", "probability", "category", "monetary",
                  "priority", "segment", "action"];
    const lines = result.rows.map((row) =>
      keys.map((k) => `"${String(row[k]).replaceAll('"', '""')}"`).join(","));
    res.type("text/csv").send([keys.join(","), ...lines].join("\n"));
  } catch (error) {
    console.error(error.message);
    res.status(503).json({ error: "Database unavailable" });
  }
});

router.get("/segments", async (req, res) => {
  if (!pool) return res.status(503).json({ error: "Database not configured" });
  try {
    const result = await pool.query(
      `SELECT segment,
              count(*)::int AS customers,
              avg(probability) AS average_risk,
              count(*) FILTER (WHERE category = 'High')::int AS high_risk,
              sum(monetary)::float8 AS spend
       FROM predictions ${WHERE}
       GROUP BY segment
       ORDER BY spend DESC`, [null, null]);
    res.json(result.rows);
  } catch (error) {
    console.error(error.message);
    res.status(503).json({ error: "Database unavailable" });
  }
});
// Saved by train_final.py, so the page shows the real test results
router.get("/model", (req, res) => {
  res.sendFile(path.join(__dirname, "..", "models", "v2.0", "metadata.json"));
});

// One customer's predictions across all snapshot dates, oldest first
router.get("/history", filters, async (req, res) => {
  const id = req.filters[1];
  if (id === null) return res.status(400).json({ error: "id is required" });
  try {
    const result = await pool.query(
      `SELECT to_char(prediction_date, 'YYYY-MM-DD') AS date,
              probability, category, monetary::float8 AS monetary
       FROM predictions
       WHERE customer_id = $1 AND model_version = '2.0'
       ORDER BY prediction_date`, [id]);
    res.json(result.rows);
  } catch (error) {
    console.error(error.message);
    res.status(503).json({ error: "Database unavailable" });
  }
});

module.exports = router;