"""Score one past snapshot, e.g. python3 src/score_snapshot.py 2011-06-01"""
import json
import sys
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import shap
from retainiq.explanations import group_effects, reasons
from retainiq.recommend import recommend

ROOT = Path(__file__).resolve().parent.parent
processed = ROOT / "data" / "processed"
date = sys.argv[1]

model = joblib.load(ROOT / "models" / "v2.0" / "model.joblib")
segments = joblib.load(ROOT / "models" / "segments_kmeans.joblib")
data = pd.read_csv(processed / "model_data_v2.csv", parse_dates=["prediction_date"])

features = list(model.feature_names_in_)
train = data[data["prediction_date"] <= "2011-03-01"]
now = data[data["prediction_date"] == date].reset_index(drop=True)
# The model must not have been trained on the snapshot it is scoring
assert date >= "2011-06-01" and len(now) > 0, "choose 2011-06-01 or later"

prepare, classifier = model[:-1], model[-1]
X_train = prepare.transform(train[features])
masker = shap.maskers.Independent(X_train, max_samples=len(X_train))
explainer = shap.LinearExplainer(classifier, masker)
effects = group_effects(explainer.shap_values(prepare.transform(now[features])),
                        features)

prob = model.predict_proba(now[features])[:, 1]
clusters = segments["model"].predict(now[segments["features"]])
high_spend = now["monetary"].quantile(0.75)

out = []
for i, row in now.iterrows():
    p = float(prob[i])
    action, why = recommend(p, row["monetary"], row["spend_change"], high_spend)
    out.append({
        "Customer ID": int(row["Customer ID"]),
        "monetary": float(row["monetary"]),
        "probability": p,
        "category": "High" if p >= 0.7 else "Medium" if p >= 0.4 else "Low",
        "priority": p * max(float(row["monetary"]), 0),
        "segment": segments["names"][clusters[i]],
        "action": action,
        "why": why,
        "reasons": reasons(effects.iloc[i]),
    })

path = processed / f"customers_{date}.json"
path.write_text(json.dumps(out))
print("Scored", len(out), "customers ->", path.relative_to(ROOT))