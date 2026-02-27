# Day 09: REST API 服务 🌐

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

