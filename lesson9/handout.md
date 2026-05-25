# 第 9 节：REST API 服务

## 学习目标

能把模型能力包装成有输入校验、响应结构和自动化测试的 HTTP 服务。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. FastAPI 路由设计

API schema 是调用方和服务方的契约。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. Pydantic 请求/响应模型

健康检查用于部署和监控系统判断服务是否可用。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 服务测试与错误处理

错误响应要帮助调用方修正输入，而不是暴露内部堆栈。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：用 FastAPI 封装模型预测服务，提供健康检查、单条预测和批量预测接口。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 接口直接接收任意字典，缺少字段和类型校验。
- 只在浏览器手动测试接口，没有自动化测试。

## 本节工程要点速记

- API schema 是调用方和服务方的契约。
- 健康检查用于部署和监控系统判断服务是否可用。
- 错误响应要帮助调用方修正输入，而不是暴露内部堆栈。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

## 🎯 学习目标

将训练好的模型包装为 **REST API**，掌握 FastAPI 框架、请求/响应模型设计、错误处理和 API 测试。

---

## 📚 知识讲解

### 1. FastAPI 基础

**FastAPI** 是一款现代、极速的 Web 框架，专门基于 Python 类型提示（Type Hints）构建 API。在机器学习模型部署场景中，它因具备自动化的 Pydantic 数据验证和比肩 Node.js / Go 的协程性能，成为了目前业界最主流的选择之一。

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

构建生产级模型服务时，遵守以下最佳实践非常重要：
- **健康检查接口**：`GET /health` — 用于负载均衡器（如 K8s、Nginx）探测服务是否存活
- **API 版本化**：`/api/v1/predict` — 保证未来接口大更新时，老旧调用方不受影响
- **错误响应统一格式**：`{"error": "message", "code": 400}` — 避免抛出原始堆栈，方便调用方解析
- **输入验证**：基于 Pydantic — 拦截非法格式（如传错数据类型），以 "Fail fast" 保护后端模型

```python
from fastapi.responses import JSONResponse
from pydantic import Field

# 1. 健康检查
@app.get("/health", tags=["System"])
def health_check():
    return {"status": "healthy", "service": "model_prediction"}

# 4. 增强输入验证
class PredictRequestV1(BaseModel):
    features: list[float] = Field(..., description="输入用于预测的数值特征列表")
    threshold: float = Field(0.5, ge=0.0, le=1.0, description="置信度阈值")

# 2. 版本化接口
@app.post("/api/v1/predict", tags=["Prediction"])
def predict_v1(request: PredictRequestV1):
    try:
        if not request.features:
            raise ValueError("特征列表不能为空")
        result = model.predict([request.features])
        return {"prediction": int(result[0]), "confidence": 0.95}
    except ValueError as e:
        # 3. 错误统一响应
        return JSONResponse(status_code=400, content={"error": str(e), "code": 400})
```

### 3. 并发与异步处理 (`async`/`await`)

模型服务中经常遭遇两类性能瓶颈，针对它们有不同的并发解决思路。

#### 概念区分：`async` 与 `await`
- `async`：修饰一个函数，声明其内部可能包含耗时等待。它就像餐厅贴出了“支持手机微信扫码点餐”的通告。
- `await`：**真正让出 CPU 的开关**。当程序遇到 `await` 去获取网络或文件数据时，会将控制权交还事件循环，此时 FastAPI 可以去处理其他并发请求。这就像顾客扫完了码不去前台死等着排队，不强行霸占服务员的时间。

#### 场景 A：网络等 I/O 密集任务（使用 `async`）
如果你的接口需要去数据库查询或从外部 Feature Store 拉取特征，这时使用 `await` 让出等待时间极其重要。

```python
import httpx

@app.post("/predict/async")
async def predict_with_external_features(user_id: int):
    # 使用协程客户端发起异步网络请求
    async with httpx.AsyncClient() as client:
        # 遇到 await，让出主线程控制权。FastAPI 趁机服务其他请求。
        response = await client.get(f"http://feature-store/api/users/{user_id}")
        data = response.json()

    features = data.get("features", [])
    pred = model.predict([features]) # 拿回数据后，再进行计算
    return {"user_id": user_id, "prediction": int(pred[0])}
```

#### 场景 B：模型计算等 CPU 密集任务（普通的 `def` 与批量推理）
诸如 Sklearn 等普通模型计算**是不能被 `await` 中断的**！若强行把它放在 `async def` 里，它会死死卡住主线程。正确做法是使用普通的 `def`，让 FastAPI 自动分配到内部线程池运行。
面对高吞吐需求时，将循环逐条预测，改为多条数据合并为一个矩阵运算的**批量预测**：

```python
import numpy as np

@app.post("/predict/batch")
def batch_predict(requests: list[PredictionRequest]):
    """批量预测：避免 for 循环浪费，发挥底层 C 级向量化计算优势"""
    # 将大量请求直接合成 Numpy 矩阵
    features_matrix = np.array([req.features for req in requests])
    preds = model.predict(features_matrix)
    return {"predictions": [int(p) for p in preds]}
```

---

## 📖 补充阅读

### REST API 与模型部署

**如何把“实验室里的模型”变成“工程上可用的产品服务”？** REST（Representational State Transfer，表述性状态转移）API 原则便是充当这两者间的核心桥梁。通过把模型包装成 REST API，不管是前端界面、手机端还是后端系统，都可以不受语言限制，直接通过标准 HTTP 请求交互数据。

**REST 核心设计原则：**
- **资源导向**：URL 代表资源实体（如 `/users`），只用名词，不能包含动词操作。
- **动作控制**：利用一致的 HTTP 动词表达意图（GET 查、POST 增、PUT/PATCH 改、DELETE 删）。
- **无状态转移**：每次请求互相独立并自带认证或路由参数，服务器不强制记忆客户端的长期会话状态。这也确保了 API 能无痛水平扩容到数百台服务器集群中。

**ML 领域的特殊性**：
标准的模型预测任务并没有典型的持久化“资源”（算出来的结果直接丢回网络供使用即可）。但业界依旧贴合 REST 精神，使用类似 `POST /predict` 处理推理：通过发 POST 传递大量的特征参数来“创造”一条计算结果，这就无需拘泥于严苛死板的 REST 教条。在此场景下，系统**并发延迟**与**极速容错机制（Fail Fast）** 往往远比极致的 URL 资源设计重要。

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
