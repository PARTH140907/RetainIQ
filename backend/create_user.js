const bcrypt = require("bcryptjs");
const { Pool } = require("pg");

async function main() {
  const email = process.argv[2];
  const password = process.env.APP_PASSWORD ?? "";
  if (!email || password.length < 8) {
    throw new Error("Give an email and a password of 8+ characters");
  }
  const pool = new Pool({ connectionString: process.env.DATABASE_URL });
  try {
    await pool.query("INSERT INTO users (email, password_hash) VALUES ($1, $2)",
      [email.toLowerCase(), await bcrypt.hash(password, 12)]);
    console.log("User created:", email);
  } finally {
    await pool.end();
  }
}

main().catch((error) => { console.error(error.message); process.exit(1); });