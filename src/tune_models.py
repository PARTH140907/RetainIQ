import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint, uniform
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from xgboost import XGBClassifier
from retainiq.folds import time_folds

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv",
                   parse_dates=["prediction_date"])

v1 = ["recency", "frequency", "monetary", "avg_order_value",
      "purchase_days", "avg_gap", "gap_std", "cancellations"]

# Turn date folds into row positions, so sklearn never shuffles time
dates = sorted(data["prediction_date"].unique())
cv = [(np.flatnonzero(data["prediction_date"].isin(train)),
       np.flatnonzero(data["prediction_date"] == valid))
      for train, valid in time_folds(
          dates, ["2010-12-01", "2011-03-01", "2011-06-01"])]

logistic = make_pipeline(FunctionTransformer(np.arcsinh), StandardScaler(),
                         LogisticRegression(max_iter=1000))

searches = {
    "Logistic": (logistic, {"logisticregression__C": loguniform(1e-3, 1e2)}, 30),
    "XGBoost": (XGBClassifier(random_state=42), {
        "n_estimators": randint(100, 600),
        "learning_rate": loguniform(0.01, 0.2),
        "max_depth": randint(2, 6),
        "min_child_weight": randint(1, 100),
        "subsample": uniform(0.6, 0.4),          # 0.6 to 1.0
        "colsample_bytree": uniform(0.6, 0.4),
        "reg_lambda": loguniform(0.1, 20),
    }, 40),
}

best = {}
for name, (model, space, n_iter) in searches.items():
    search = RandomizedSearchCV(model, space, n_iter=n_iter, cv=cv,
                                scoring="average_precision",
                                random_state=42, refit=False)
    search.fit(data[v1], data["inactive"])

    i = search.best_index_
    scores = [search.cv_results_[f"split{f}_test_score"][i] for f in range(3)]
    best[name] = {"mean_pr_auc": float(search.best_score_),
                  "fold_pr_auc": [float(s) for s in scores],
                  "params": {k: float(v) for k, v in search.best_params_.items()}}

    print(f"\n{name}: mean PR-AUC {search.best_score_:.4f}")
    print("  folds (Dec, Mar, Jun):", [round(float(s), 4) for s in scores])
    for key, value in search.best_params_.items():
        print(f"  {key} = {value:.4g}")

# The rule agreed before tuning
gain = best["XGBoost"]["mean_pr_auc"] - best["Logistic"]["mean_pr_auc"]
wins = sum(x > l for x, l in zip(best["XGBoost"]["fold_pr_auc"],
                                 best["Logistic"]["fold_pr_auc"]))
winner = "XGBoost" if gain >= 0.01 and wins == 3 else "Logistic"
print(f"\nXGBoost gain: {gain:+.4f}, folds won: {wins}/3 -> keep {winner}")

(ROOT / "models" / "tuning_results.json").write_text(json.dumps(best, indent=2))