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

### Precision and recall at the risk cut-offs (test set)
| Cut-off | Flagged | True positives | False positives | False negatives | True negatives | Precision | Recall |
|---|---|---|---|---|---|---|---|
| 0.4 | 1982 | 989 | 993 | 99 | 687 | 0.499 | 0.909 |
| 0.7 | 794 | 477 | 317 | 611 | 1363 | 0.601 | 0.438 |

High-risk customers (predicted 70% or more) became inactive 60% of the time, so the model overstates risk on this period.

**Live demo:** https://retainiq-fnqn.onrender.com
(free hosting: the first load can take about a minute)

## Architecture

```mermaid
flowchart LR
  subgraph Offline["Offline (run on my Mac)"]
    D[Online Retail II] --> C[Cleaning and features]
    C --> M[Logistic Regression model]
    C --> S[Batch scoring]
    M --> S
    S --> J[customers.json]
  end

  subgraph Online["Online (Render)"]
    B[Browser dashboard] -->|GET /api/customers| N[Node.js + Express]
    A[API client] -->|POST /api/predict| N
    N -->|POST /predict| F[FastAPI]
  end

  J --> N
  M --> F
```

## Run locally
From the project folder, with Python 3.14 and Node.js installed:

```bash
python3.14 -m pip install -r requirements.txt
python3.14 -m uvicorn ml_api.main:app
```

In a second terminal:

```bash
cd backend
npm install
node server.js
```

Then open http://localhost:3000.


## Run V2 with Docker
Needs Docker Desktop. Create `.env` once (never commit it):

```bash
echo "POSTGRES_PASSWORD=$(openssl rand -hex 16)" > .env
echo "JWT_SECRET=$(openssl rand -hex 32)" >> .env
docker compose up --build -d
```

Create a login (password of 8+ characters):

```bash
printf "New password: "; read -rs APP_PASSWORD; echo; export APP_PASSWORD
docker compose exec -e APP_PASSWORD web node create_user.js you@example.com
unset APP_PASSWORD
```

Then open http://localhost:3000/v2.html.
