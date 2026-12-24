from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from retainiq.folds import time_folds

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv",
                   parse_dates=["prediction_date"])

v1 = ["recency", "frequency", "monetary", "avg_order_value",
      "purchase_days", "avg_gap", "gap_std", "cancellations"]
dates = sorted(data["prediction_date"].unique())

plt.figure(figsize=(6, 5))
plt.plot([0, 1], [0, 1], "--", color="grey", label="Perfect")

print("fold        predicted  actual     gap   Brier")
for train_dates, valid_date in time_folds(
        dates, ["2010-12-01", "2011-03-01", "2011-06-01"]):
    train = data[data["prediction_date"].isin(train_dates)]
    valid = data[data["prediction_date"] == valid_date]

    model = make_pipeline(FunctionTransformer(np.arcsinh), StandardScaler(),
                          LogisticRegression(C=0.01, max_iter=1000))
    model.fit(train[v1], train["inactive"])
    prob = model.predict_proba(valid[v1])[:, 1]

    predicted, actual_rate = prob.mean(), valid["inactive"].mean()
    print(f"{valid_date.date()}  {predicted:9.3f}  {actual_rate:6.3f}  "
          f"{predicted - actual_rate:+6.3f}  "
          f"{brier_score_loss(valid['inactive'], prob):.4f}")

    actual, mean_pred = calibration_curve(valid["inactive"], prob,
                                          n_bins=10, strategy="quantile")
    plt.plot(mean_pred, actual, marker="o", label=str(valid_date.date()))

plt.xlabel("Predicted risk")
plt.ylabel("Actual inactive fraction")
plt.legend()
plt.tight_layout()
plt.savefig(ROOT / "docs" / "calibration.png", dpi=120)
print("Saved docs/calibration.png")