import pandas as pd

from retainiq.features import WINDOW_DAYS

# Postage, discounts and manual adjustments are not products
CHARGES = ["POST", "DOT", "C2", "D", "M", "m", "ADJUST"]


def make_behaviour(clean, prediction_date):
    """Product variety and share of purchase value that was cancelled."""
    P = pd.Timestamp(prediction_date)
    start = P - pd.Timedelta(days=WINDOW_DAYS)

    past = clean[(clean["InvoiceDate"] >= start) & (clean["InvoiceDate"] < P)]
    buys = past[past["is_purchase"]]
    returns = past[past["Invoice"].str.startswith("C")
                   & ~past["StockCode"].isin(CHARGES)]

    bought = buys.groupby("Customer ID")["Amount"].sum()
    # Cancelled amounts are negative, so flip the sign
    returned = -returns.groupby("Customer ID")["Amount"].sum()

    result = pd.DataFrame({
        "product_diversity": buys.groupby("Customer ID")["StockCode"].nunique(),
    })
    result["return_ratio"] = returned.reindex(result.index, fill_value=0) / bought
    result["prediction_date"] = P
    return result.reset_index()