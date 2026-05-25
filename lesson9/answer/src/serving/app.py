"""FastAPI ML 推理服务。"""

from __future__ import annotations

from typing import Any

import numpy as np
from fastapi import FastAPI, HTTPException
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier

from serving.schemas import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    HealthResponse,
    PredictionRequest,
    PredictionResponse,
)

app = FastAPI(title="ML Inference API")

# 启动时训练一个简单模型
_iris = load_iris()
_model = RandomForestClassifier(n_estimators=100, random_state=42)
_model.fit(_iris.data, _iris.target)

@app.get("/health", response_model=HealthResponse)
async def health_check() -> dict[str, Any]:
    """健康检查。"""
    return {"status": "healthy", "model_loaded": True, "model_version": "v1.0.0"}


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest) -> dict[str, Any]:
    """单条预测。"""
    try:
        features = np.array(request.features).reshape(1, -1)
        prediction = int(_model.predict(features)[0])
        probabilities = _model.predict_proba(features)[0]
        confidence = float(np.max(probabilities))
        return {
            "prediction": prediction, 
            "confidence": confidence,
            "model_version": "v1.0.0"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/predict/batch", response_model=BatchPredictionResponse)
async def batch_predict(request: BatchPredictionRequest) -> dict[str, Any]:
    """批量预测。"""
    features = np.array(request.instances)
    predictions = _model.predict(features).tolist()
    return {"predictions": predictions, "model_version": "v1.0.0"}
