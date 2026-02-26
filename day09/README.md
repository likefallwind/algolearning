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
---

## 📖 补充阅读

### REST API 设计原则

REST 不只是"用 HTTP 传 JSON"，它有一套成熟的设计原则：
- **资源导向**：URL 代表资源（名词），HTTP 方法代表操作（动词）
- **无状态**：每个请求携带所有必需信息，服务器不存储会话
- **统一接口**：GET 读取、POST 创建、PUT 更新、DELETE 删除
- **版本化**：`/api/v1/predict` 或 Header 中 `Accept-Version: v1`

但 ML 推理 API 通常只需要 `POST /predict`，不需要完整的 RESTful 设计。更重要的是**延迟、吞吐量和错误处理**。

推荐阅读：
- [REST API 设计最佳实践](https://restfulapi.net/) — REST 设计完整指南
- [Google API 设计指南](https://cloud.google.com/apis/design) — 业界标杆

### 同步 vs 异步推理

| 模式 | 适用场景 | 延迟要求 |
|------|---------|---------|
| 同步推理 | 实时预测（如推荐系统） | < 100ms |
| 异步推理 | 批量预测（如报表生成） | 无严格要求 |
| 流式推理 | 大模型文本生成 | 首 token 快 |

FastAPI 天然支持 async/await，但 sklearn 模型推理本身是 CPU 密集型同步操作。真正需要异步的场景是 I/O 密集型（如调用外部 API）。

推荐阅读：
- [FastAPI 异步教程](https://fastapi.tiangolo.com/async/) — 何时用 async
- [BentoML](https://www.bentoml.com/) — 专门为 ML 模型设计的服务框架
- [Triton Inference Server](https://developer.nvidia.com/triton-inference-server) — NVIDIA 的高性能推理服务器

### API 网关与模型服务架构

在生产环境中，模型 API 前面通常还有：
- **API Gateway**（如 Kong, Nginx）：认证、限流、路由
- **负载均衡器**：分发请求到多个实例
- **服务网格**（如 Istio）：服务间通信管理

推荐阅读：
- [ML 系统设计面试](https://www.amazon.com/Designing-Machine-Learning-Systems-Production-Ready/dp/1098107969) — Chip Huyen 的经典著作

---

## 📖 参考资源

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [Pydantic v2](https://docs.pydantic.dev/)
