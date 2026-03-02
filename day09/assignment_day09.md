# Day 09: REST API 服务 🌐

![Day09 Assignment](assets/day09_assignment.png)


## 📝 作业要求

### 场景说明

模型训练好了、序列化保存了，现在要让它对外提供服务。今天你将使用 **FastAPI** 将模型包装为 REST API，实现健康检查、单个预测和批量预测三个接口。FastAPI 的优势在于自动生成 API 文档（Swagger UI）、自动验证请求体（Pydantic）和原生异步支持。

---

### 任务 1：`src/serving/schemas.py` — 请求/响应模型

使用 Pydantic 定义 API 的数据模型（参考 Day02 的 Pydantic 用法）：

```python
class HealthResponse(BaseModel):
    """健康检查响应。(已提供)"""
    status: str = "healthy"
    model_loaded: bool = False

class PredictionRequest(BaseModel):
    """单个预测请求。"""
    features: list[float]           # 特征向量，如 [5.1, 3.5, 1.4, 0.2]

class PredictionResponse(BaseModel):
    """单个预测响应。"""
    prediction: int                 # 预测类别
    confidence: float               # 置信度

class BatchPredictionRequest(BaseModel):
    """批量预测请求。"""
    instances: list[list[float]]    # 多个特征向量

class BatchPredictionResponse(BaseModel):
    """批量预测响应。"""
    predictions: list[int]          # 多个预测结果
```

> 💡 **提示**：`ErrorResponse` 已提供（包含 `error` 和 `detail` 字段），用于统一的错误响应格式。

**验收**：Schema 定义完整，能通过 Pydantic 验证。

---

### 任务 2：`src/serving/app.py` — FastAPI 应用

已提供 FastAPI 应用骨架和三个路由装饰器，你需要实现它们的逻辑：

```python
@app.get("/health")
async def health_check() -> dict:
    """返回服务状态和模型加载状态。"""
    # 返回 {"status": "healthy", ...}

@app.post("/predict")
async def predict(request: PredictionRequest) -> dict:
    """单个预测。"""
    # 1. 从 request.features 获取特征
    # 2. 调用模型预测: model.predict([request.features])
    # 3. 返回 {"prediction": int(result), "confidence": ...}

@app.post("/predict/batch")
async def batch_predict(request: BatchPredictionRequest) -> dict:
    """批量预测。"""
    # 1. 从 request.instances 获取多组特征
    # 2. 调用模型批量预测: model.predict(request.instances)
    # 3. 返回 {"predictions": [int(r) for r in results]}
```

> 💡 **提示**：
> - 需要在模块顶层或应用启动时加载模型（如使用 `sklearn.datasets.load_iris` 训练一个简单模型）
> - `predict` 函数需要接收 `PredictionRequest` 参数才能获取请求体
> - 使用 `try/except` 包裹预测逻辑，出错时返回 HTTP 500 或使用 `HTTPException`

---

### 任务 3：`src/serving/model_loader.py` — 模型加载器（可选）

实现模型的懒加载：应用启动时加载模型到内存，避免每次请求都重新加载。

---

### 任务 4：API 测试

测试文件已提供在 `tests/test_api.py`，使用 FastAPI 的 `TestClient` 测试所有接口。

> 💡 **提示**：`TestClient` 的使用方式：
> ```python
> from fastapi.testclient import TestClient
> from serving.app import app
> client = TestClient(app)
> response = client.get("/health")
> response = client.post("/predict", json={"features": [5.1, 3.5, 1.4, 0.2]})
> ```

---

## ✅ 最终验收

```bash
make install && make lint && make test
# 本地运行服务（可选）:
# uvicorn serving.app:app --reload
# 访问 Swagger 文档: http://localhost:8000/docs
```

---

## 🌟 扩展挑战（可选）

1. 添加请求日志中间件，记录每次请求的耗时
2. 添加输入验证：特征数量是否与模型期望一致
3. 实现 API 版本化：`/api/v1/predict`
