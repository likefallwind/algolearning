"""请求/响应模型定义。"""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """健康检查响应。"""

    status: str = "healthy"
    model_loaded: bool = False


class PredictionRequest(BaseModel):
    """单个预测请求。"""

    # TODO: 定义 features 字段 (list[float])
    ...


class PredictionResponse(BaseModel):
    """单个预测响应。"""

    # TODO: 定义 prediction 和 confidence 字段
    ...


class BatchPredictionRequest(BaseModel):
    """批量预测请求。"""

    # TODO: 定义 instances 字段 (list[list[float]])
    ...


class BatchPredictionResponse(BaseModel):
    """批量预测响应。"""

    # TODO: 定义 predictions 字段
    ...


class ErrorResponse(BaseModel):
    """错误响应。"""

    error: str
    detail: str = ""
