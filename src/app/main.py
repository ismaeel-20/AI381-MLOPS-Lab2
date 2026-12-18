
import json
from pathlib import Path
from time import perf_counter

import joblib
import pandas as pd
from fastapi import FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "artifacts" / "model.joblib"

app = FastAPI(title="AI381 Lab 3 Churn API")

model = joblib.load(MODEL_PATH)
METADATA_PATH = ROOT / "artifacts" / "metadata.json"
with open(METADATA_PATH, encoding="utf-8") as f:
    metadata = json.load(f)


REQUESTS = Counter("http_requests_total", "API responses", ["path", "status"])
LATENCY = Histogram(
    "http_request_duration_seconds", "API latency", ["path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 5),
)
PROBABILITY = Histogram(
    "churn_prediction_probability", "Predicted churn probability",
    buckets=tuple(i / 10 for i in range(11)),
)
# Expose zero counts before the first scrape.
for code in ("200", "500"):
    REQUESTS.labels("/predict", code)


@app.middleware("http")
async def measure(request: Request, call_next):
    path = request.url.path
    if path not in {"/predict", "/health"}:
        return await call_next(request)
    start = perf_counter()
    status = "500"
    try:
        response = await call_next(request)
        status = str(response.status_code)
        return response
    finally:
        REQUESTS.labels(path, status).inc()
        LATENCY.labels(path).observe(perf_counter() - start)


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})


class Customer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tenure_months: int = Field(ge=0)
    monthly_charges: float = Field(ge=0)
    support_calls: int = Field(ge=0)
    contract: str
    internet_service: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_version": metadata["model_version"],
        "mlflow_run_id": metadata["mlflow_run_id"],
    }


@app.post("/predict")
def predict(customer: Customer):
    data = customer.model_dump()

    X = pd.DataFrame([data])

    probability = float(model.predict_proba(X)[0, 1])

    PROBABILITY.observe(probability)
    return {"churn_probability": round(probability, 3)}
