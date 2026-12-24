from retainiq.explanations import group_effects, reasons

features = ["recency", "frequency", "monetary", "avg_order_value",
            "purchase_days", "avg_gap", "gap_std", "cancellations"]
# Customer 16446, from your output
values = [[0.09, 0.17, 0.23, 0.99, 0.61, -0.14, 0.04, 0.06]]

result = group_effects(values, features)
print(reasons(result.iloc[0]))

assert abs(result.iloc[0].sum() - sum(values[0])) < 1e-9   # nothing lost
assert abs(result.loc[0, "How much they spend"] - 1.22) < 1e-9
assert abs(result.loc[0, "How often they buy"] - 0.68) < 1e-9
print("PASS")