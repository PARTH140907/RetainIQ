import json
from datetime import date
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv",
                   parse_dates=["prediction_date"])

FEATURES = ["recency", "frequency", "monetary", "avg_order_value",
            "purchase_days", "avg_gap", "gap_std", "cancellations"]

# Same split as V1, so the comparison is like for like
train = data[data["prediction_date"] <= "2011-03-01"]
test = data[data["prediction_date"] == "2011-09-01"]
y = test["inactive"].to_numpy()

model = make_pipeline(FunctionTransformer(np.arcsinh), StandardScaler(),
                      LogisticRegression(C=0.01, max_iter=1000))
model.fit(train[FEATURES], train["inactive"])


def evaluate(fitted):
    prob = fitted.predict_proba(test[FEATURES])[:, 1]
    k = int(len(y) * 0.10)
    top = np.argsort(-prob, kind="stable")[:k]
    return {"pr_auc": average_precision_score(y, prob),
            "roc_auc": roc_auc_score(y, prob),
            "precision_at_10": y[top].mean(),
            "recall_at_10": y[top].sum() / y.sum(),
            "brier": brier_score_loss(y, prob)}


old = evaluate(joblib.load(ROOT / "models" / "retainiq_logreg.joblib"))
new = evaluate(model)
print(pd.DataFrame({"V1": old, "V2": new}).round(4).to_string())

folder = ROOT / "models" / "v2.0"
folder.mkdir(exist_ok=True)
joblib.dump(model, folder / "model.joblib")
metadata = {
    "version": "2.0",
    "created": str(date.today()),
    "algorithm": "LogisticRegression",
    "C": 0.01,
    "features": FEATURES,
    "train_prediction_dates": [str(train["prediction_date"].min().date()),
                               str(train["prediction_date"].max().date())],
    "train_rows": len(train),
    "test_prediction_date": "2011-09-01",
    "test_metrics": {k: round(float(v), 4) for k, v in new.items()},
    "sklearn_version": sklearn.__version__,
    "limitations": ["Probabilities shift with the season",
                    "September 2011 had already been examined in V1"],
}
(folder / "metadata.json").write_text(json.dumps(metadata, indent=2))
print("Saved", folder.relative_to(ROOT))