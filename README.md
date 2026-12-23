# RetainIQ
Predicts which customers will make no purchase in the next 90 days, and ranks them for follow-up.

**Data:** [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)

**Architecture:** Dashboard → Node.js → FastAPI → Logistic Regression
(the customer table is scored in advance)

## Method
- Eligible: at least one purchase in the previous 180 days
- Features from those 180 days; label from the following 90
- Train: June 2010 to March 2011; validation: June 2011; test: September 2011
- Priority = risk × net spend in the last 180 days (not expected revenue)

## Test results
| Metric | Recency baseline | Logistic Regression |
|---|---|---|
| PR-AUC | 0.543 | 0.587 |
| ROC-AUC | 0.657 | 0.733 |
| Precision@10% | 0.630 | 0.667 |
| Recall@10% | 0.160 | 0.169 |

Model Brier score: 0.219. Test inactive rate: 39.3%.

## Limitations
- Only two years of data, with strong seasonality
- Probabilities may be overstated when inactivity rates fall
- Large spenders can rank high despite low risk
- Identical transaction rows are kept as real purchases
- The dashboard shows a historical snapshot, not live data

## Dashboard
![RetainIQ dashboard](docs/dashboard.png)