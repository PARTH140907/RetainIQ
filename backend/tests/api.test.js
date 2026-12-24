// Set fake settings BEFORE loading the routes, which read them on load.
// No test here reaches the database.
process.env.DATABASE_URL = "postgresql://localhost:1/unused";
process.env.JWT_SECRET = "test-secret";

const express = require("express");
const jwt = require("jsonwebtoken");
const request = require("supertest");
const auth = require("../auth");

const app = express();
app.use(express.json());
app.use("/api/v2", auth.router);
app.use("/api/v2", auth.requireAuth, require("../customers_v2"));

const bearer = (secret, options = { expiresIn: "1h" }) =>
  `Bearer ${jwt.sign({ sub: "1" }, secret, options)}`;

test.each(["customers", "export", "segments", "model", "history?id=1"])(
  "%s needs a login", async (route) => {
    const res = await request(app).get(`/api/v2/${route}`);
    expect(res.status).toBe(401);
  });

test("a token signed with another secret is rejected", async () => {
  const res = await request(app).get("/api/v2/model")
    .set("Authorization", bearer("wrong-secret"));
  expect(res.status).toBe(401);
});

test("an expired token is rejected", async () => {
  const res = await request(app).get("/api/v2/model")
    .set("Authorization", bearer("test-secret", { expiresIn: -10 }));
  expect(res.status).toBe(401);
});

test("a valid token can read the model details", async () => {
  const res = await request(app).get("/api/v2/model")
    .set("Authorization", bearer("test-secret"));
  expect(res.status).toBe(200);
  expect(res.body.version).toBe("2.0");
});

test.each(["customers?category=bad", "customers?id=abc", "customers?limit=1000",
  "customers?page=0", "history"])("bad input is rejected: %s", async (route) => {
  const res = await request(app).get(`/api/v2/${route}`)
    .set("Authorization", bearer("test-secret"));
  expect(res.status).toBe(400);
});

test("login needs both fields", async () => {
  const res = await request(app).post("/api/v2/login").send({ email: "a@b.com" });
  expect(res.status).toBe(400);
});
