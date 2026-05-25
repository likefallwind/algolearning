"""FastAPI 请求/响应模型模块。"""

from pydantic import BaseModel

class HealthResponse(BaseModel):
    """健康检查响应。"""
    status: str = "healthy"
    model_loaded: bool = False
    model_version: str = "v1.0.0"

class PredictionRequest(BaseModel):
    """单个预测请求。"""
    features: list[float]

class PredictionResponse(BaseModel):
    """单个预测响应。"""
    prediction: int
    confidence: float
    model_version: str = "v1.0.0"

class BatchPredictionRequest(BaseModel):
    """批量预测请求。"""
    instances: list[list[float]]

class BatchPredictionResponse(BaseModel):
    """批量预测响应。"""
    predictions: list[int]
    model_version: str = "v1.0.0"

class ErrorResponse(BaseModel):
    """统一错误响应。"""
    error: str
    detail: str
