from __future__ import annotations

import time
from typing import Annotated

import numpy as np
from fastapi import Depends, FastAPI, Header
from pydantic import BaseModel, Field

from ab_testing.router import ABRouter, ExperimentAnalyzer

app = FastAPI(title="Credit Risk API")


class PredictRequest(BaseModel):
    applicant_id: int
    annual_income: float = Field(gt=0)
    debt_to_income: float = Field(ge=0, le=1)
    credit_score: int = Field(ge=300, le=850)
    employment_years: int = Field(ge=0)
    loan_amount: float = Field(gt=0)
    loan_purpose: str = Field(pattern="^(mortgage|car|education|personal)$")


class BatchRequest(BaseModel):
    requests: list[PredictRequest] = Field(min_length=1, max_length=100)


class _DefaultModel:
    def predict(self, X: np.ndarray) -> list[str]:
        return ["low"] * len(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return np.array([[0.72, 0.20, 0.08]] * len(X))


_model = _DefaultModel()
_router = ABRouter(models={"v1.0.0": _model}, weights={"v1.0.0": 1.0})
_analyzer = ExperimentAnalyzer()


def get_model() -> object:
    return _model


def _features(request: PredictRequest) -> list[float]:
    purpose_index = {"mortgage": 0.0, "car": 1.0, "education": 2.0, "personal": 3.0}
    return [
        request.annual_income,
        request.debt_to_income,
        float(request.credit_score),
        float(request.employment_years),
        request.loan_amount,
        purpose_index[request.loan_purpose],
    ]


def _predict_one(request: PredictRequest, model: object, version: str = "v1.0.0") -> dict[str, object]:
    start = time.perf_counter()
    X = np.array([_features(request)], dtype=float)
    prediction = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    labels = ["low", "medium", "high"]
    return {
        "prediction": prediction,
        "confidence": {label: float(value) for label, value in zip(labels, proba, strict=False)},
        "model_version": version,
        "latency_ms": max((time.perf_counter() - start) * 1000, 0.001),
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "model_version": "v1.0.0"}


@app.post("/api/v1/predict")
def predict(
    request: PredictRequest,
    model: Annotated[object, Depends(get_model)],
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> dict[str, object]:
    version = "v1.0.0"
    routed_model = model
    if x_user_id:
        version, routed_model = _router.route(x_user_id)
    result = _predict_one(request, routed_model, version)
    _analyzer.collect(version, outcome=result["prediction"] == "low")
    return result


@app.post("/api/v1/predict/batch")
def predict_batch(
    body: BatchRequest,
    model: Annotated[object, Depends(get_model)],
) -> dict[str, list[dict[str, object]]]:
    return {"predictions": [_predict_one(request, model) for request in body.requests]}


@app.get("/api/v1/model/info")
def model_info() -> dict[str, str]:
    return {"version": "v1.0.0", "format": "sklearn"}


@app.get("/api/v1/experiment/report")
def experiment_report() -> dict[str, object]:
    report = _analyzer.get_report()
    return report if report else {"v1.0.0": {"total": 0, "success_rate": 0.0}, "p_value": 1.0}

