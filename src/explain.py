from pathlib import Path
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

ROOT = Path(__file__).resolve().parent.parent
model = joblib.load(ROOT / "models" / "v2.0" / "model.joblib")
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv",
                   parse_dates=["prediction_date"])

features = list(model.feature_names_in_)
train = data[data["prediction_date"] <= "2011-03-01"]
current = data[data["prediction_date"] == "2011-09-01"]

# The pipeline is: preprocessing (all steps but the last) + classifier
prepare, classifier = model[:-1], model[-1]
X_train = prepare.transform(train[features])
X_now = prepare.transform(current[features])

# Use every training row as the reference group, not a random 100
masker = shap.maskers.Independent(X_train, max_samples=len(X_train))
explainer = shap.LinearExplainer(classifier, masker)
values = explainer.shap_values(X_now)   # one row per customer, in log-odds

# Check: base value + SHAP values must equal the model's own output
rebuilt = explainer.expected_value + values.sum(axis=1)
assert np.allclose(rebuilt, classifier.decision_function(X_now)), "SHAP mismatch"
print("Additivity check: PASS")

print("\nAverage size of each feature's effect:")
importance = pd.Series(np.abs(values).mean(axis=0), index=features)
print(importance.sort_values(ascending=False).round(3).to_string())

# Explain the highest-risk customer
prob = model.predict_proba(current[features])[:, 1]
i = int(prob.argmax())
print(f"\nCustomer {current['Customer ID'].iloc[i]}: risk {prob[i]:.1%}")
local = pd.DataFrame({"value": current[features].iloc[i],
                      "shap": values[i]}, index=features)
for name, row in local.sort_values("shap", key=abs, ascending=False).iterrows():
    effect = "raises" if row["shap"] > 0 else "lowers"
    print(f"  {name} = {row['value']:.1f} {effect} risk ({row['shap']:+.2f})")

# Plot with original values for colour
shap.summary_plot(values, current[features], show=False)
plt.tight_layout()
plt.savefig(ROOT / "docs" / "shap_summary.png", dpi=120)
print("Saved docs/shap_summary.png")