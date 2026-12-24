from pathlib import Path
import pandas as pd
from retainiq.features import make_features
from retainiq.trends import make_trends
from retainiq.behaviour import make_behaviour

data_dir = Path(__file__).resolve().parent.parent / "data" / "processed"
clean = pd.read_csv(data_dir / "transactions_clean.csv",
                    parse_dates=["InvoiceDate"],
                    dtype={"Invoice": str, "StockCode": str})
v1 = pd.read_csv(data_dir / "model_data.csv", parse_dates=["prediction_date"])
keys = ["Customer ID", "prediction_date"]


def all_features(transactions, P):
    table = make_features(transactions, P)
    for extra in (make_trends(transactions, P), make_behaviour(transactions, P)):
        table = table.merge(extra, on=keys, validate="one_to_one")
    return table


dates = sorted(v1["prediction_date"].unique())

# Leakage test: deleting everything from P onwards must change nothing
for P in dates:
    past_only = clean[clean["InvoiceDate"] < P]
    pd.testing.assert_frame_equal(all_features(clean, P),
                                  all_features(past_only, P))
print("Leakage test: PASS")

features = pd.concat([all_features(clean, P) for P in dates], ignore_index=True)
data = v1[keys + ["inactive"]].merge(features, on=keys, validate="one_to_one")
assert len(data) == len(v1), "rows were lost in the merge"
data.to_csv(data_dir / "model_data_v2.csv", index=False)

print("Shape:", data.shape)
print("Missing values:", data.isna().sum().sum())
print("return_ratio above 1:", (data["return_ratio"] > 1).sum())

# Pairs of features that carry almost the same information
corr = data.drop(columns=keys + ["inactive"]).corr(method="spearman")
print("Pairs with |correlation| above 0.8:")
for i, a in enumerate(corr.columns):
    for b in corr.columns[i + 1:]:
        if abs(corr.loc[a, b]) > 0.8:
            print(f"  {a} / {b}: {corr.loc[a, b]:.2f}")