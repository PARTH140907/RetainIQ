import pandas as pd

GROUPS = {
    "How often they buy": ["frequency", "purchase_days", "avg_gap", "gap_std"],
    "How much they spend": ["monetary", "avg_order_value"],
    "How recently they bought": ["recency"],
    "Cancellations": ["cancellations"],
}


def group_effects(values, features):
    """Add up SHAP values within each group, one row per customer."""
    table = pd.DataFrame(values, columns=features)
    grouped = [f for cols in GROUPS.values() for f in cols]
    assert sorted(grouped) == sorted(features), "a feature is missing from GROUPS"
    return pd.DataFrame({name: table[cols].sum(axis=1)
                         for name, cols in GROUPS.items()})


def reasons(row, top=3):
    """Turn one customer's grouped effects into the biggest factors."""
    names = row.abs().sort_values(ascending=False).index[:top]
    return [{"factor": n,
             "effect": "raises risk" if row[n] > 0 else "lowers risk",
             "size": round(float(abs(row[n])), 2)} for n in names]