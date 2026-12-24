# RetainIQ

[![Tests](https://github.com/PARTH140907/RetainIQ/actions/workflows/tests.yml/badge.svg)](https://github.com/PARTH140907/RetainIQ/actions/workflows/tests.yml)

RetainIQ predicts which customers will make no purchase in the next 90 days, explains why, and ranks them for follow-up.

![RetainIQ dashboard](docs/dashboard.png)

## What it does
- Ranks 2,768 customers by risk × recent net spend
- Shows the main factors and a suggested action for each customer
- Groups customers into four segments
- Keeps prediction history across snapshot dates
- Has a login, search, risk filter and CSV export

**Stack:** Python, scikit-learn, FastAPI, Node.js, Express, PostgreSQL, Docker, GitHub Actions

## Architecture
```mermaid
flowchart LR
  subgraph Offline
    D[Online Retail II] --> F[Cleaning and features] --> S[Batch scoring and segments]
  end
  subgraph Docker[Docker Compose]
    L[Loader] --> P[(PostgreSQL)]
    B[Browser dashboard] -->|login, /api/v2| N[Node.js + Express]
    N --> P
    N -->|/api/predict| M[FastAPI model service]
  end
  S --> L
```

## Run it
Needs Docker Desktop. From the project folder, create `.env` once (never commit it):

```bash
echo "POSTGRES_PASSWORD=$(openssl rand -hex 16)" > .env
echo "JWT_SECRET=$(openssl rand -hex 32)" >> .env
```

Start everything:

```bash
docker compose up --build -d
```

Create a login (password of 8+ characters):

```bash
printf "New password: "; read -rs APP_PASSWORD; echo; export APP_PASSWORD
docker compose exec -e APP_PASSWORD web node create_user.js you@example.com
unset APP_PASSWORD
```

Open http://localhost:3000. To stop: `docker compose down`.

## Method
- Data: [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- Eligible: at least one purchase in the previous 180 days
- Features from those 180 days; label from the following 90
- Training snapshots: June 2010 to March 2011; validation: June 2011; test: September 2011
- Priority = risk × net spend in the last 180 days (not expected revenue)

## Results
Test set, September 2011:

| Metric | Recency baseline | Logistic Regression |
|---|---|---|
| PR-AUC | 0.543 | 0.587 |
| ROC-AUC | 0.657 | 0.733 |
| Precision@10% | 0.630 | 0.667 |
| Recall@10% | 0.160 | 0.169 |

Brier score: 0.219. Test inactive rate: 39.3%.

**Why Logistic Regression:** across three time folds, Random Forest and XGBoost showed no consistent improvement over it. See [experiments](docs/experiments.md).

**Monitoring:** input drift stayed low (PSI at most 0.033), yet the average predicted risk was 13.5 points above the actual rate in September. Input checks alone did not catch this, so outcomes need checking too.

## Tests
```bash
python -m pytest
cd backend && npm ci && npm test
```

## Limitations
- Only two years of data, with strong seasonality
- Probabilities can be overstated when inactivity rates fall
- Large spenders can rank high despite low risk
- September 2011 had already been examined before this version was tested on it
- Identical transaction rows are kept as real purchases
- The dashboard shows a historical snapshot, not live data
- Login has no rate limit, so it is meant for local use
