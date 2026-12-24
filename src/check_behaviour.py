import pandas as pd
from retainiq.behaviour import make_behaviour

# Prediction date: 1 June 2011
rows = [
    (1, "100",  "85123A", "2011-05-01", 80, True),
    (1, "100",  "22423",  "2011-05-01", 20, True),
    (1, "101",  "22423",  "2011-05-10", 100, True),
    (1, "C102", "22423",  "2011-05-12", -50, False),   # real return
    (1, "C103", "POST",   "2011-05-12", -10, False),   # charge: ignored
    (2, "200",  "22423",  "2011-05-20", 40, True),
]
clean = pd.DataFrame(rows, columns=["Customer ID", "Invoice", "StockCode",
                                    "InvoiceDate", "Amount", "is_purchase"])
clean["InvoiceDate"] = pd.to_datetime(clean["InvoiceDate"])

result = make_behaviour(clean, "2011-06-01").set_index("Customer ID")
print(result[["product_diversity", "return_ratio"]])

assert result.loc[1, "product_diversity"] == 2
assert result.loc[1, "return_ratio"] == 0.25      # 50 / 200
assert result.loc[2, "product_diversity"] == 1
assert result.loc[2, "return_ratio"] == 0
print("PASS")