from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from retainiq.folds import time_folds
from xgboost import XGBClassifier

path = Path(__file__).resolve().parent.parent / "data" / "processed" / "model_data_v2.csv"
data = pd.read_csv(path, parse_dates=["prediction_date"])

v1 = ["recency", "frequency", "monetary", "avg_order_value",
      "purchase_days", "avg_gap", "gap_std", "cancellations"]
all13 = v1 + ["spend_change", "purchase_change", "recent_activity_ratio",
              "product_diversity", "return_ratio"]


def logistic():
    return make_pipeline(FunctionTransformer(np.arcsinh), StandardScaler(),
                         LogisticRegression(max_iter=1000))


def forest():
    # Trees only compare values, so no scaling is needed
    return RandomForestClassifier(n_estimators=300, min_samples_leaf=50,
                                  random_state=42, n_jobs=-1)

def boosted():
    # Many shallow trees, each correcting the errors of the earlier ones
    return XGBClassifier(n_estimators=200, learning_rate=0.03, max_depth=3,
                         min_child_weight=20, subsample=0.8,
                         colsample_bytree=0.8, random_state=42)

candidates = {
    "Recency baseline": (None, ["recency"]),
    "Logistic (8)": (logistic, v1),
    "Forest (8)": (forest, v1),
    "Forest (13)": (forest, all13),
    "XGBoost (8)": (boosted, v1),
    "XGBoost (13)": (boosted, all13),
}

dates = sorted(data["prediction_date"].unique())
folds = time_folds(dates, ["2010-12-01", "2011-03-01", "2011-06-01"])

results = []
for train_dates, valid_date in folds:
    train = data[data["prediction_date"].isin(train_dates)]
    valid = data[data["prediction_date"] == valid_date]
    y = valid["inactive"].to_numpy()

    for name, (build, features) in candidates.items():
        if build is None:
            score = valid["recency"].to_numpy()
            brier = np.nan   # recency is not a probability
        else:
            model = build().fit(train[features], train["inactive"])
            score = model.predict_proba(valid[features])[:, 1]
            brier = brier_score_loss(y, score)

        k = int(len(y) * 0.10)
        top = np.argsort(-score, kind="stable")[:k]
        results.append({
            "model": name,
            "fold": valid_date.date(),
            "PR-AUC": average_precision_score(y, score),
            "ROC-AUC": roc_auc_score(y, score),
            "Precision@10%": y[top].mean(),
            "Recall@10%": y[top].sum() / y.sum(),
            "Brier": brier,
        })

results = pd.DataFrame(results)
print(results.round(4).to_string(index=False))
print("\nAverage over the three folds:")
print(results.drop(columns="fold").groupby("model", sort=False).mean().round(4).to_string())