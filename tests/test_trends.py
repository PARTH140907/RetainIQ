import pandas as pd
from retainiq.trends import make_trends


def test_customer_who_only_bought_earlier():
    clean = pd.DataFrame({
        "Customer ID": [1],
        "Invoice": ["100"],
        "InvoiceDate": pd.to_datetime(["2011-01-10"]),
        "Amount": [200],
        "is_purchase": [True],
    })
    row = make_trends(clean, "2011-06-01").iloc[0]

    assert row["spend_change"] == -200
    assert row["purchase_change"] == -1
    assert row["recent_activity_ratio"] == 0