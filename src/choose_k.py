from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv")
data = data[data["prediction_date"] == "2011-06-01"]

FEATURES = ["recency", "frequency", "monetary",
            "avg_order_value", "product_diversity"]

# arcsinh shrinks huge values and also works with zero and negatives
X = StandardScaler().fit_transform(np.arcsinh(data[FEATURES]))

ks = list(range(2, 9))
inertias, silhouettes = [], []

print("k  inertia  silhouette  smallest cluster")
for k in ks:
    model = KMeans(n_clusters=k, n_init=10, random_state=42)
    labels = model.fit_predict(X)
    inertias.append(model.inertia_)
    silhouettes.append(silhouette_score(X, labels))
    print(f"{k}  {inertias[-1]:7.0f}  {silhouettes[-1]:10.3f}  "
          f"{np.bincount(labels).min():16d}")

fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
left.plot(ks, inertias, marker="o")
left.set(title="Elbow method", xlabel="k", ylabel="Inertia")
right.plot(ks, silhouettes, marker="o")
right.set(title="Silhouette score", xlabel="k")
fig.tight_layout()
fig.savefig(ROOT / "docs" / "choose_k.png", dpi=120)
print("Saved docs/choose_k.png")