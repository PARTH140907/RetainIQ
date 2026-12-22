from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "retainiq_logreg.joblib"
model = joblib.load(MODEL_PATH)  # loaded once, at startup
app = FastAPI(title="RetainIQ API")

class Customer(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    recency: float = Field(ge=0, le=180)
    frequency: int = Field(ge=1)
    monetary: float
    avg_order_value: float = Field(gt=0)
    purchase_days: int = Field(ge=1)
    avg_gap: float = Field(ge=0, le=180)
    gap_std: float = Field(ge=0, le=180)
    cancellations: int = Field(ge=0)

@app.post("/predict")
def predict(customer: Customer):
    row = pd.DataFrame([customer.model_dump()])
    risk = float(model.predict_proba(row)[0, 1])
    category = "High" if risk >= 0.7 else "Medium" if risk >= 0.4 else "Low"
    return {
        "inactivity_probability": round(risk, 4),
        "risk_category": category,
        "priority_score": round(risk * max(customer.monetary, 0), 2),
    }