# Day 09: REST API 服务 🌐

## 🎯 学习目标

将训练好的模型包装为 **REST API**，掌握 FastAPI 框架、请求/响应模型设计、错误处理和 API 测试。

---

## 📚 知识讲解

### 1. FastAPI 基础

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="ML Prediction Service", version="1.0.0")

class PredictionRequest(BaseModel):
    features: list[float]

class PredictionResponse(BaseModel):
    prediction: int
    confidence: float

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    try:
        result = model.predict([request.features])
        return PredictionResponse(prediction=int(result[0]), confidence=0.95)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### 2. API 设计最佳实践

- **健康检查接口**：`GET /health` — 用于负载均衡器探测
- **API 版本化**：`/api/v1/predict`
- **错误响应统一格式**：`{"error": "message", "code": 400}`
- **输入验证**：Pydantic 自动校验请求体

### 3. 异步处理

```python
@app.post("/predict/batch")
async def batch_predict(requests: list[PredictionRequest]):
    """批量预测，适合大量请求场景。"""
    results = []
    for req in requests:
        pred = model.predict([req.features])
        results.append(int(pred[0]))
    return {"predictions": results}
```

---

## 📝 作业要求

#### 1. `src/serving/schemas.py` — 请求/响应模型
定义 `PredictionRequest`, `PredictionResponse`, `HealthResponse`, `BatchPredictionRequest`, `BatchPredictionResponse`。

#### 2. `src/serving/app.py` — FastAPI 应用
实现 `GET /health`, `POST /predict`, `POST /predict/batch` 接口。

#### 3. `src/serving/model_loader.py` — 模型加载器
实现模型的懒加载（启动时加载模型到内存）。

#### 4. `tests/test_api.py` — API 集成测试
使用 `httpx` + `pytest` 测试所有接口。

---

## ✅ 验收标准

```bash
make install && make lint && make test
# 运行服务: uvicorn serving.app:app --reload
# 访问文档: http://localhost:8000/docs
```

## 📖 参考资源

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [Pydantic v2](https://docs.pydantic.dev/)
