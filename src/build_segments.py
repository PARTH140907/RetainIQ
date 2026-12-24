from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv")

FEATURES = ["recency", "frequency", "monetary",
            "avg_order_value", "product_diversity"]
# Ordered from highest to lowest median spend
NAMES = ["Frequent high spenders", "Recent regulars",
         "Lapsing big-basket buyers", "Occasional small buyers"]

# Fit once on June 2011
train = data[data["prediction_date"] == "2011-06-01"]
model = make_pipeline(FunctionTransformer(np.arcsinh), StandardScaler(),
                      KMeans(n_clusters=4, n_init=10, random_state=42))
labels = model.fit_predict(train[FEATURES])

# Cluster numbers are arbitrary, so attach names by median spend
order = train["monetary"].groupby(labels).median().sort_values(ascending=False).index
name_of = dict(zip(order, NAMES))

joblib.dump({"model": model, "names": name_of, "features": FEATURES},
            ROOT / "models" / "segments_kmeans.joblib")

# Assign segments to the dashboard snapshot (no refitting)
current = data[data["prediction_date"] == "2011-09-01"].copy()
current["segment"] = [name_of[c] for c in model.predict(current[FEATURES])]
current[["Customer ID", "segment"]].to_csv(
    ROOT / "data" / "processed" / "segments.csv", index=False)

summary = current.groupby("segment")[["recency", "frequency", "monetary"]].median()
summary.insert(0, "customers", current["segment"].value_counts())
print(summary.to_string())