from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
model = joblib.load(ROOT / "models" / "retainiq_logreg.joblib")
data = pd.read_csv(ROOT / "data" / "processed" / "model_data.csv")
data = data[data["prediction_date"] == "2011-09-01"].copy()

data["probability"] = model.predict_proba(data[list(model.feature_names_in_)])[:, 1]
data["category"] = pd.cut(data["probability"], [0, 0.4, 0.7, 1], right=False,
                          labels=["Low", "Medium", "High"], include_lowest=True)
data["priority"] = data["probability"] * data["monetary"].clip(lower=0)

columns = ["Customer ID", "probability", "category", "monetary", "priority"]
output = data[columns].sort_values("priority", ascending=False)
output.to_json(ROOT / "backend" / "customers.json", orient="records")

print(len(output))
print(output.head())
print(output["category"].value_counts())