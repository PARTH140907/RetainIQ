#!/bin/bash
# RetainIQ: one-step PostgreSQL setup for macOS.
# Store this file as RetainIQ/db/setup_database.sh
# Run it with:  bash db/setup_database.sh
# Safe to run more than once.

set -e   # stop at the first error

DB_NAME="retainiq"
DB_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "1/5 Checking Homebrew and PostgreSQL..."
if ! command -v brew >/dev/null; then
    echo "Homebrew was not found. Install it from https://brew.sh and run this again."
    exit 1
fi
if ! brew list postgresql@18 >/dev/null 2>&1; then
    brew install postgresql@18
fi
export PATH="$(brew --prefix postgresql@18)/bin:$PATH"

echo "2/5 Starting the PostgreSQL server..."
pg_isready -q || brew services start postgresql@18
for i in $(seq 1 30); do
    if pg_isready -q; then break; fi
    sleep 1
done
if ! pg_isready; then
    echo "The server did not start. Run 'brew services list' and send me the output."
    exit 1
fi

echo "3/5 Creating the database..."
if psql -d "$DB_NAME" -c "SELECT 1" >/dev/null 2>&1; then
    echo "Database '$DB_NAME' already exists."
else
    createdb "$DB_NAME"
    echo "Database '$DB_NAME' created."
fi

echo "4/5 Writing schema.sql and creating the tables..."
cat > "$DB_DIR/schema.sql" << 'SQL'
CREATE TABLE IF NOT EXISTS model_versions (
    version    TEXT PRIMARY KEY,
    algorithm  TEXT NOT NULL,
    created    DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS predictions (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id     INTEGER NOT NULL REFERENCES customers,
    model_version   TEXT NOT NULL REFERENCES model_versions,
    prediction_date DATE NOT NULL,
    probability     DOUBLE PRECISION NOT NULL CHECK (probability BETWEEN 0 AND 1),
    category        TEXT NOT NULL CHECK (category IN ('Low', 'Medium', 'High')),
    monetary        NUMERIC(12, 2) NOT NULL,
    priority        DOUBLE PRECISION NOT NULL CHECK (priority >= 0),
    segment         TEXT NOT NULL,
    action          TEXT NOT NULL,
    why             TEXT NOT NULL,
    reasons         JSONB NOT NULL,
    UNIQUE (customer_id, model_version, prediction_date)
);
SQL
psql -d "$DB_NAME" -v ON_ERROR_STOP=1 -q -f "$DB_DIR/schema.sql"
psql -d "$DB_NAME" -c '\dt'

echo "5/5 Testing that a probability of 1.5 is rejected..."
# Everything here is inside a transaction that is never committed
result=$(psql -d "$DB_NAME" -v ON_ERROR_STOP=1 2>&1 << 'SQL' || true
BEGIN;
INSERT INTO model_versions VALUES ('2.0', 'LogisticRegression', '2026-12-24')
    ON CONFLICT DO NOTHING;
INSERT INTO customers VALUES (16446) ON CONFLICT DO NOTHING;
INSERT INTO predictions
    (customer_id, model_version, prediction_date, probability, category,
     monetary, priority, segment, action, why, reasons)
VALUES
    (16446, '2.0', '2011-09-01', 1.5, 'High', 2.90, 4.35,
     'Occasional small buyers', 'Low-cost re-engagement', 'constraint test', '[]');
ROLLBACK;
SQL
)
echo "$result"

if echo "$result" | grep -q "violates check constraint"; then
    echo "PASS: the database is ready and rejects bad probabilities."
else
    echo "FAIL: send me everything printed above."
    exit 1
fi
