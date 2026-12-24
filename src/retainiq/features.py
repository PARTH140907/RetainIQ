import pandas as pd

WINDOW_DAYS = 180


def make_features(clean, prediction_date):
    """Return one row of V1 features per eligible customer."""
    P = pd.Timestamp(prediction_date)
    start = P - pd.Timedelta(days=WINDOW_DAYS)

    # Only transactions before P: nothing from the future
    past = clean[(clean["InvoiceDate"] >= start) & (clean["InvoiceDate"] < P)]
    buys = past[past["is_purchase"]]
    by_customer = buys.groupby("Customer ID")

    f = pd.DataFrame({
        "recency": (P - by_customer["InvoiceDate"].max()).dt.days,
        "frequency": by_customer["Invoice"].nunique(),
    })
    f["monetary"] = past.groupby("Customer ID")["Amount"].sum()
    f["avg_order_value"] = by_customer["Amount"].sum() / f["frequency"]

    # Gaps between distinct purchase days
    days = buys.assign(day=buys["InvoiceDate"].dt.normalize())
    days = days[["Customer ID", "day"]].drop_duplicates()
    days = days.sort_values(["Customer ID", "day"])
    days["gap"] = days.groupby("Customer ID")["day"].diff().dt.days
    gaps = days.groupby("Customer ID")["gap"]

    f["purchase_days"] = days.groupby("Customer ID").size()
    f["avg_gap"] = gaps.mean().fillna(WINDOW_DAYS)
    f["gap_std"] = gaps.std().fillna(WINDOW_DAYS)

    cancels = past[past["Invoice"].str.startswith("C")]
    f["cancellations"] = cancels.groupby("Customer ID")["Invoice"].nunique()
    f["cancellations"] = f["cancellations"].fillna(0)

    f["prediction_date"] = P
    return f.reset_index()