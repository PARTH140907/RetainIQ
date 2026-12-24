from pathlib import Path
import joblib
import pandas as pd
from sklearn.metrics import average_precision_score
from retainiq.drift import psi

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv",
                   parse_dates=["prediction_date"])
model = joblib.load(ROOT / "models" / "v2.0" / "model.joblib")
features = list(model.feature_names_in_)
data["predicted_risk"] = model.predict_proba(data[features])[:, 1]

# Reference: the snapshots the model was trained on
reference = data[data["prediction_date"] <= "2011-03-01"]
dates = ["2011-06-01", "2011-09-01"]

drift = pd.DataFrame(index=features + ["predicted_risk"])
for date in dates:
    now = data[data["prediction_date"] == date]
    drift[date] = [psi(reference[c], now[c]) for c in drift.index]
print("PSI against the training data:")
print(drift.round(3).to_string())
drift.to_csv(ROOT / "docs" / "drift.csv", index_label="column")

# Once the 90 days have passed, compare predictions with what happened
print("\ndate        predicted  actual  PR-AUC")
for date in dates:
    now = data[data["prediction_date"] == date]
    print(f"{date}  {now['predicted_risk'].mean():9.3f}  "
          f"{now['inactive'].mean():6.3f}  "
          f"{average_precision_score(now['inactive'], now['predicted_risk']):.3f}")