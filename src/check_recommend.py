from retainiq.recommend import recommend

assert recommend(0.7, 100, 0, 500)[0] == "Low-cost re-engagement"
assert recommend(0.7, 600, 0, 500)[0] == "Personalised re-engagement"
assert recommend(0.5, 600, 0, 500)[0] == "Personal check-in"
assert recommend(0.3, 600, 0, 500)[0] == "Loyalty programme"
assert recommend(0.7, 500, 0, 500)[0] == "Personalised re-engagement"
assert recommend(0.3, 100, -50, 500)[0] == "Product recommendations"
assert recommend(0.3, 100, 0, 500)[0] == "No special action"
assert recommend(0.4, 600, 0, 500)[0] == "Personal check-in"
print("PASS")