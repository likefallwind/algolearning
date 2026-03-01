"""FastAPI 应用主模块。"""

from fastapi import FastAPI

app = FastAPI(
    title="ML Prediction Service",
    description="模型推理 REST API",
    version="1.0.0",
)


@app.get("/health")
async def health_check() -> dict:  # type: ignore[type-arg]
    """健康检查接口。"""
    # TODO: 返回服务状态和模型加载状态
    raise NotImplementedError("请实现 health_check")


@app.post("/predict")
async def predict() -> dict:  # type: ignore[type-arg]
    """单个预测接口。

    接收 PredictionRequest，返回 PredictionResponse。
    """
    # TODO: 实现预测逻辑
    raise NotImplementedError("请实现 predict")


@app.post("/predict/batch")
async def batch_predict() -> dict:  # type: ignore[type-arg]
    """批量预测接口。

    接收 BatchPredictionRequest，返回 BatchPredictionResponse。
    """
    # TODO: 实现批量预测
    raise NotImplementedError("请实现 batch_predict")
