
const express = require("express");
const app = express();
app.use(express.json());

const ML_URL = process.env.ML_URL || "http://127.0.0.1:8000";
const FIELDS = ["recency", "frequency", "monetary", "avg_order_value",
                "purchase_days", "avg_gap", "gap_std", "cancellations"];

app.post("/api/predict", async (req, res) => {
  const body = req.body ?? {};
  const invalid = FIELDS.filter((f) => typeof body[f] !== "number");
  if (invalid.length) {
    return res.status(400).json({ error: "Missing or non-numeric fields", invalid });
  }

  try {
    const response = await fetch(`${ML_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(5000),
    });
    res.status(response.status).json(await response.json());
  } catch (error) {
    console.error(error.message);
    res.status(503).json({ error: "Prediction service unavailable" });
  }
});

const path = require("path");
app.use(express.static(path.join(__dirname, "../frontend")));
app.get("/api/customers", (req, res) =>
  res.sendFile(path.join(__dirname, "customers.json")));
const auth = require("./auth");
app.use("/api/v2", auth.router);
app.use("/api/v2", auth.requireAuth, require("./customers_v2"));
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Backend on port ${PORT}`));