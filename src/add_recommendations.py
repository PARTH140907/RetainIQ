import json
from pathlib import Path
import pandas as pd
from retainiq.recommend import recommend

ROOT = Path(__file__).resolve().parent.parent
path = ROOT / "backend" / "customers_v2.json"
customers = pd.DataFrame(json.loads(path.read_text()))

data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv")
now = data[data["prediction_date"] == "2011-09-01"]
change = now.set_index("Customer ID")["spend_change"]

high_spend = customers["monetary"].quantile(0.75)
results = [recommend(p, m, change[i], high_spend)
           for i, p, m in zip(customers["Customer ID"],
                              customers["probability"],
                              customers["monetary"])]

customers["action"] = [action for action, _ in results]
customers["why"] = [why for _, why in results]
path.write_text(json.dumps(customers.to_dict(orient="records")))

print(f"High spend means at least £{high_spend:,.2f}")
print(customers["action"].value_counts().to_string())