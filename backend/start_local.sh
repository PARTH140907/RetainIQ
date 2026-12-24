export DATABASE_URL=postgresql://localhost:5433/retainiq
export JWT_SECRET=$(openssl rand -hex 32)
node server.js
