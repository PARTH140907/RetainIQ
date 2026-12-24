import pandas as pd
from retainiq.trends import make_trends

# Prediction date: 1 June 2011
rows = [
    (1, "A1", "2011-01-10", 500, True),
    (1, "A2", "2011-05-10", 100, True),
    (2, "B1", "2011-05-20", 500, True),
    (2, "B2", "2011-06-05", 999, True),   # future: must be ignored
]
clean = pd.DataFrame(rows, columns=["Customer ID", "Invoice", "InvoiceDate",
                                    "Amount", "is_purchase"])
clean["InvoiceDate"] = pd.to_datetime(clean["InvoiceDate"])

result = make_trends(clean, "2011-06-01").set_index("Customer ID")
print(result)

assert result.loc[1, "spend_change"] == -400
assert result.loc[1, "purchase_change"] == 0
assert result.loc[2, "spend_change"] == 500
assert result.loc[2, "purchase_change"] == 1
assert result.loc[1, "recent_activity_ratio"] == 0.5   # 1 / (1 + 1)
assert result.loc[2, "recent_activity_ratio"] == 1.0   # 1 / (1 + 0)
print("PASS")