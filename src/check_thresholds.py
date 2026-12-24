from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from retainiq.folds import time_folds

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv",
                   parse_dates=["prediction_date"])

v1 = ["recency", "frequency", "monetary", "avg_order_value",
      "purchase_days", "avg_gap", "gap_std", "cancellations"]
dates = sorted(data["prediction_date"].unique())

rows = []
for train_dates, valid_date in time_folds(
        dates, ["2010-12-01", "2011-03-01", "2011-06-01"]):
    train = data[data["prediction_date"].isin(train_dates)]
    valid = data[data["prediction_date"] == valid_date]

    model = make_pipeline(FunctionTransformer(np.arcsinh), StandardScaler(),
                          LogisticRegression(C=0.01, max_iter=1000))
    model.fit(train[v1], train["inactive"])
    prob = model.predict_proba(valid[v1])[:, 1]
    y = valid["inactive"].to_numpy()

    for threshold in [0.3, 0.4, 0.5, 0.6, 0.7]:
        flagged = prob >= threshold
        rows.append({
            "fold": valid_date.date(),
            "threshold": threshold,
            "flagged %": 100 * flagged.mean(),
            "precision": y[flagged].mean() if flagged.any() else np.nan,
            "recall": y[flagged].sum() / y.sum(),
        })

print(pd.DataFrame(rows).round(3).to_string(index=False))