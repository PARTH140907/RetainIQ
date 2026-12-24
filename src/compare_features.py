from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from retainiq.folds import time_folds

path = Path(__file__).resolve().parent.parent / "data" / "processed" / "model_data_v2.csv"
data = pd.read_csv(path, parse_dates=["prediction_date"])

v1 = ["recency", "frequency", "monetary", "avg_order_value",
      "purchase_days", "avg_gap", "gap_std", "cancellations"]
new = ["spend_change", "purchase_change", "recent_activity_ratio",
       "product_diversity", "return_ratio"]
redundant = ["purchase_days", "cancellations", "purchase_change"]
feature_sets = {
    "V1 (8)": v1,
    "V2 all (13)": v1 + new,
    "V2 reduced (10)": [f for f in v1 + new if f not in redundant],
}

dates = sorted(data["prediction_date"].unique())
folds = time_folds(dates, ["2010-12-01", "2011-03-01", "2011-06-01"])

results = []
for name, features in feature_sets.items():
    for train_dates, valid_date in folds:
        train = data[data["prediction_date"].isin(train_dates)]
        valid = data[data["prediction_date"] == valid_date]

        model = make_pipeline(FunctionTransformer(np.arcsinh), StandardScaler(),
                              LogisticRegression(max_iter=1000))
        model.fit(train[features], train["inactive"])
        prob = model.predict_proba(valid[features])[:, 1]

        k = int(len(valid) * 0.10)
        top = np.argsort(-prob, kind="stable")[:k]
        results.append({
            "features": name,
            "fold": valid_date.date(),
            "PR-AUC": average_precision_score(valid["inactive"], prob),
            "ROC-AUC": roc_auc_score(valid["inactive"], prob),
            "Precision@10%": valid["inactive"].to_numpy()[top].mean(),
        })

results = pd.DataFrame(results)
print(results.round(4).to_string(index=False))
print("\nAverage over the three folds:")
print(results.groupby("features", sort=False)[
    ["PR-AUC", "ROC-AUC", "Precision@10%"]].mean().round(4))