"""FastAPI ML 推理服务。"""

from __future__ import annotations

from typing import Any

import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier

app = FastAPI(title="ML Inference API")

# 启动时训练一个简单模型
_iris = load_iris()
_model = RandomForestClassifier(n_estimators=100, random_state=42)
_model.fit(_iris.data, _iris.target)


class PredictRequest(BaseModel):
    """单条预测请求。"""
    features: list[float]


class PredictResponse(BaseModel):
    """单条预测响应。"""
    prediction: int
    model_version: str = "v1.0.0"


class BatchPredictRequest(BaseModel):
    """批量预测请求。"""
    instances: list[list[float]]


class BatchPredictResponse(BaseModel):
    """批量预测响应。"""
    predictions: list[int]
    model_version: str = "v1.0.0"


class HealthResponse(BaseModel):
    """健康检查响应。"""
    status: str
    model_version: str = "v1.0.0"


@app.get("/health", response_model=HealthResponse)
async def health_check() -> dict[str, str]:
    """健康检查。"""
    return {"status": "healthy", "model_version": "v1.0.0"}


@app.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest) -> dict[str, Any]:
    """单条预测。"""
    features = np.array(request.features).reshape(1, -1)
    prediction = int(_model.predict(features)[0])
    return {"prediction": prediction, "model_version": "v1.0.0"}


@app.post("/predict/batch", response_model=BatchPredictResponse)
async def batch_predict(request: BatchPredictRequest) -> dict[str, Any]:
    """批量预测。"""
    features = np.array(request.instances)
    predictions = _model.predict(features).tolist()
    return {"predictions": predictions, "model_version": "v1.0.0"}
