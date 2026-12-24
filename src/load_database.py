import json
import os
import sys
from pathlib import Path
import psycopg
from psycopg.types.json import Jsonb

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("DATABASE_URL", "dbname=retainiq port=5433")
# Optional arguments: a scored JSON file and its prediction date
SOURCE = sys.argv[1] if len(sys.argv) > 1 else ROOT / "backend" / "customers_v2.json"
PREDICTION_DATE = sys.argv[2] if len(sys.argv) > 2 else "2011-09-01"

meta = json.loads((ROOT / "models" / "v2.0" / "metadata.json").read_text())
customers = json.loads(Path(SOURCE).read_text())

SQL = """
INSERT INTO predictions
  (customer_id, model_version, prediction_date, probability, category,
   monetary, priority, segment, action, why, reasons)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (customer_id, model_version, prediction_date) DO UPDATE SET
  probability = EXCLUDED.probability, category = EXCLUDED.category,
  monetary = EXCLUDED.monetary, priority = EXCLUDED.priority,
  segment = EXCLUDED.segment, action = EXCLUDED.action,
  why = EXCLUDED.why, reasons = EXCLUDED.reasons
"""

# One transaction: everything is saved, or nothing is
with psycopg.connect(URL) as conn, conn.cursor() as cur:
    cur.execute("INSERT INTO model_versions VALUES (%s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (meta["version"], meta["algorithm"], meta["created"]))
    cur.executemany("INSERT INTO customers VALUES (%s) ON CONFLICT DO NOTHING",
                    [(c["Customer ID"],) for c in customers])
    cur.executemany(SQL, [
        (c["Customer ID"], meta["version"], PREDICTION_DATE, c["probability"],
         c["category"], c["monetary"], c["priority"], c["segment"],
         c["action"], c["why"], Jsonb(c["reasons"]))
        for c in customers])
    cur.execute("SELECT count(*) FROM predictions "
                "WHERE model_version = %s AND prediction_date = %s",
                (meta["version"], PREDICTION_DATE))
    print("Rows in predictions:", cur.fetchone()[0])