import pandas as pd

from retainiq.features import WINDOW_DAYS


def make_trends(clean, prediction_date):
    """Compare the last 90 days with the 90 days before them."""
    P = pd.Timestamp(prediction_date)
    start = P - pd.Timedelta(days=WINDOW_DAYS)
    middle = P - pd.Timedelta(days=WINDOW_DAYS // 2)

    past = clean[(clean["InvoiceDate"] >= start) & (clean["InvoiceDate"] < P)]
    buys = past[past["is_purchase"]]
    customers = pd.Index(sorted(buys["Customer ID"].unique()), name="Customer ID")

    def totals(rows, raw):
        spend = raw.groupby("Customer ID")["Amount"].sum()
        orders = rows.groupby("Customer ID")["Invoice"].nunique()
        # A customer with no activity in this half gets 0
        return (spend.reindex(customers, fill_value=0),
                orders.reindex(customers, fill_value=0))

    spend_new, orders_new = totals(buys[buys["InvoiceDate"] >= middle],
                                   past[past["InvoiceDate"] >= middle])
    spend_old, orders_old = totals(buys[buys["InvoiceDate"] < middle],
                                   past[past["InvoiceDate"] < middle])

    trends = pd.DataFrame({
        "spend_change": spend_new - spend_old,
        "purchase_change": orders_new - orders_old,
        "recent_activity_ratio": orders_new / (orders_new + orders_old),
    })
    trends["prediction_date"] = P
    return trends.reset_index()

