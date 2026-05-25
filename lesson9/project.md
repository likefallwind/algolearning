# 第 9 节项目：REST API 服务

## 你将学到什么

通过这个项目，你将亲手体验 FastAPI 路由设计、Pydantic 请求/响应模型、服务测试与错误处理 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

用 FastAPI 封装模型预测服务，提供健康检查、单条预测和批量预测接口。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

## 任务分解

### Task 1：阅读脚手架和测试
**目标：** 找出 `src/`、配置文件和 `test/` 中已经给出的接口与行为约束。
**提示：** 先运行一次测试，记录失败信息，再回到代码中定位 TODO 或缺失逻辑。

### Task 2：实现核心工程逻辑
**目标：** 围绕本节核心知识点补全项目代码或配置。
**提示：** 每次只实现一个小行为，并用最相关的测试验证。

### Task 3：完善质量检查
**目标：** 让本节项目通过格式、静态检查和单元测试。
**提示：** 优先使用 `make lint`、`make test` 或项目文档中的验收命令。

### Task 4：对照参考实现复盘
**目标：** 完成后再阅读 `answer/`，比较你的实现与参考实现的接口、边界处理和测试覆盖。
**提示：** 重点看设计差异，不要只看代码行数是否一致。

## 参考实现

完整参考实现放在本节 `answer/` 目录。建议先独立完成，再打开参考实现对照。

## 验收标准

- [ ] 能在本节目录内完成依赖安装或环境准备。
- [ ] 能通过本节 `project.md` 下方原始任务中的核心验收命令。
- [ ] 能说明本节 2-3 个核心知识点分别落在哪些代码或配置中。
- [ ] 能根据测试失败信息定位并修复问题。

## 挑战任务（选做）

- 为关键函数补充更严格的边界测试。
- 为项目增加一条真实工程中常见的错误输入，并给出清晰错误信息。
- 用 README 或注释记录一次你认为重要的工程取舍。

## 原项目任务说明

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

测试文件已提供在 `test/test_api.py`，使用 FastAPI 的 `TestClient` 测试所有接口。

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
