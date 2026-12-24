def recommend(probability, spend, spend_change, high_spend):
    """Return (action, why). The first matching rule wins."""
    high_risk = probability >= 0.7
    medium_risk = 0.4 <= probability < 0.7
    valuable = spend >= high_spend
    facts = f"risk {probability:.0%}, spend £{spend:,.0f}"

    if high_risk and valuable:
        return "Personalised re-engagement", f"High risk, high spend ({facts})"
    if high_risk:
        return "Low-cost re-engagement", f"High risk, lower spend ({facts})"
    if medium_risk and valuable:
        return "Personal check-in", f"Medium risk, high spend ({facts})"
    if valuable:
        return "Loyalty programme", f"Low risk, high spend ({facts})"
    if spend_change < 0:
        return "Product recommendations", f"Spending has declined ({facts})"
    return "No special action", f"No rule matched ({facts})"