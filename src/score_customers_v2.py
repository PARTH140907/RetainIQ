import json
from pathlib import Path
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from retainiq.explanations import group_effects, reasons

ROOT = Path(__file__).resolve().parent.parent
processed = ROOT / "data" / "processed"
model = joblib.load(ROOT / "models" / "v2.0" / "model.joblib")
data = pd.read_csv(processed / "model_data_v2.csv", parse_dates=["prediction_date"])
segments = pd.read_csv(processed / "segments.csv")

features = list(model.feature_names_in_)
train = data[data["prediction_date"] <= "2011-03-01"]
current = data[data["prediction_date"] == "2011-09-01"]
current = current.merge(segments, on="Customer ID", validate="one_to_one")
assert len(current) == 2768, "customers were lost in the merge"

prepare, classifier = model[:-1], model[-1]
X_train = prepare.transform(train[features])
masker = shap.maskers.Independent(X_train, max_samples=len(X_train))
explainer = shap.LinearExplainer(classifier, masker)
values = explainer.shap_values(prepare.transform(current[features]))
effects = group_effects(values, features)

prob = model.predict_proba(current[features])[:, 1]
out = current[["Customer ID", "monetary", "segment"]].copy()
out["probability"] = prob
out["category"] = np.select([prob >= 0.7, prob >= 0.4], ["High", "Medium"], "Low")
out["priority"] = prob * out["monetary"].clip(lower=0)
out["reasons"] = [reasons(row) for _, row in effects.iterrows()]
out = out.sort_values("priority", ascending=False)

(ROOT / "backend" / "customers_v2.json").write_text(
    json.dumps(out.to_dict(orient="records")))

# Waterfall plot for the highest-risk customer
i = int(prob.argmax())
shap.plots.waterfall(shap.Explanation(
    values=effects.iloc[i].to_numpy(),
    base_values=float(np.ravel(explainer.expected_value)[0]),
    feature_names=list(effects.columns)), show=False)
plt.tight_layout()
plt.savefig(ROOT / "docs" / "shap_waterfall.png", dpi=120, bbox_inches="tight")

print("Saved", len(out), "customers")
print(pd.crosstab(out["segment"], out["category"]).to_string())