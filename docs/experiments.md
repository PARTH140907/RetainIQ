## Phase 2: feature comparison (24 Dec 2026)
- Model: Logistic Regression; 3 time folds (Dec 2010, Mar 2011, Jun 2011)
- Mean PR-AUC: V1 0.7541, all 13 features 0.7518, reduced 10 0.7519
- Decision: keep V1 features for Logistic Regression; retest with tree models
- September 2011 test set not used

## Phase 4: model comparison (24 Dec 2026)
- Mean PR-AUC: recency 0.7011, Logistic 0.7541, Forest(8) 0.7519, XGBoost(8) 0.7562
- Mean Precision@10%: recency 0.7583, Logistic 0.8114, Forest(8) 0.7934, XGBoost(8) 0.7999
- No consistent winner over Logistic Regression, so it stays
- Rule for tuning: XGBoost must gain 0.01+ PR-AUC and win all 3 folds
