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
