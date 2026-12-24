from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
data = pd.read_csv(ROOT / "data" / "processed" / "model_data_v2.csv")
data = data[data["prediction_date"] == "2011-06-01"].copy()

FEATURES = ["recency", "frequency", "monetary",
            "avg_order_value", "product_diversity"]
K = 4

X = StandardScaler().fit_transform(np.arcsinh(data[FEATURES]))
data["cluster"] = KMeans(n_clusters=K, n_init=10, random_state=42).fit_predict(X)

# Describe each cluster using the original, unscaled values
profile = data.groupby("cluster")[FEATURES].median()
profile.insert(0, "customers", data["cluster"].value_counts())
# "inactive" was NOT used for clustering; it only helps describe the groups
profile["inactive_rate"] = data.groupby("cluster")["inactive"].mean()
print(profile.round(2).T.to_string())

# PCA squeezes 5 features into 2 axes, only for drawing
pca = PCA(n_components=2)
points = pca.fit_transform(X)
print("Variation shown in the plot:", round(pca.explained_variance_ratio_.sum(), 2))

plt.figure(figsize=(7, 5))
for c in range(K):
    mine = data["cluster"].to_numpy() == c
    plt.scatter(points[mine, 0], points[mine, 1], s=8, alpha=0.5, label=f"Cluster {c}")
plt.xlabel("PCA 1")
plt.ylabel("PCA 2")
plt.legend()
plt.tight_layout()
plt.savefig(ROOT / "docs" / "clusters.png", dpi=120)
print("Saved docs/clusters.png")