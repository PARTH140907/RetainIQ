from pathlib import Path
import pandas as pd
from retainiq.features import make_features

data_dir = Path(__file__).resolve().parent.parent / "data" / "processed"
clean = pd.read_csv(data_dir / "transactions_clean.csv",
                    parse_dates=["InvoiceDate"],
                    dtype={"Invoice": str, "StockCode": str})
old = pd.read_csv(data_dir / "model_data.csv", parse_dates=["prediction_date"])

new = pd.concat([make_features(clean, P) for P in old["prediction_date"].unique()])

keys = ["Customer ID", "prediction_date"]
columns = [c for c in new.columns if c not in keys]
old = old.set_index(keys).sort_index()[columns]
new = new.set_index(keys).sort_index()[columns]

pd.testing.assert_frame_equal(old, new, check_dtype=False, check_index_type=False)
print("PASS:", len(new), "rows match V1")