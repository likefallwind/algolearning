# 第 15 节项目：综合项目：端到端 MLOps 流水线

## 你将学到什么

通过这个项目，你将亲手体验 端到端系统集成、生产级信用风险评估、MLOps 闭环验收 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

整合前 14 节能力，构建一个覆盖数据、训练、评估、部署、监控、CI/CD 和 A/B 测试的信用风险评估系统。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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

## 背景

你受雇于一家金融科技公司，需要独立构建一套**端到端的信用风险评估 MLOps 系统**。该系统将实现从原始数据接收、特征工程、模型训练与调优，到在线推理服务、实时监控、A/B 实验的完整生产级闭环。

你的 Leader 提了一个要求：**全程不能有任何"玩具代码"——所有代码必须满足工程化规范，就像真实工程项目一样。**

---

## 🗺️ 系统架构

```
原始申请数据
     │
     ▼
[Day 02] Pydantic 数据验证 & ETL 管道
     │  ── 类型校验、业务规则、结构化日志
     ▼
[Day 03] sklearn Pipeline 特征工程
     │  ── 自定义 Transformer、训练/推理一致性
     ▼
[Day 04] Hydra 配置管理 + MLflow 实验追踪
     │  ── 可复现实验、参数/指标/工件全记录
     ▼
[Day 05] Trainer 框架训练
     │  ── EarlyStopping、ModelCheckpoint 回调
     ▼
[Day 07] Optuna 超参搜索
     │  ── 贝叶斯优化 + 剪枝，寻找最优超参
     ▼
[Day 06] 多维度模型评估 + 自动报告生成
     │  ── MetricsCalculator、CrossValidator、ReportGenerator
     ▼
[Day 08] 模型序列化 & 版本注册
     │  ── joblib / ONNX 双格式、ModelRegistry
     ▼
[Day 09] FastAPI REST 服务
     │  ── /predict（单条）、/predict/batch（批量）、/health
     ▼
[Day 11] 性能优化
     │  ── ONNX Runtime 推理、LRU 缓存、动态批处理
     ▼
[Day 12] Prometheus 监控 + 数据漂移检测 (KS 检验)
     │  ── Counter / Histogram / Gauge + 告警阈值
     ▼
[Day 14] A/B Testing 路由
     │  ── 流量分配、卡方显著性检验
     ▼
[Day 10] Docker 多阶段镜像 + Docker Compose 编排
     │  ── API 服务 + Prometheus + Grafana 一键启动
     ▼
[Day 13] GitHub Actions CI/CD 质量门控
         ── lint + test + 模型精度门控 + 自动构建
```

---

## 📁 目录结构要求

你的提交必须严格遵守以下结构（[Day 01] 规范）：

```
credit_risk_system/
├── pyproject.toml          # 项目元数据 + ruff/mypy 配置
├── Makefile                # install / lint / test / train / serve / all
├── Dockerfile              # 多阶段构建
├── docker-compose.yml      # 编排 API + Prometheus + Grafana
├── .github/
│   └── workflows/
│       └── ci.yml          # GitHub Actions CI/CD 流水线
├── config/
│   └── config.yaml         # Hydra 配置文件
├── data/
│   ├── raw/                # 原始数据（不提交）
│   └── processed/          # 处理后数据
├── models/                 # 模型版本目录（不提交）
├── reports/                # 自动生成的评估报告
├── prometheus/
│   └── prometheus.yml      # Prometheus 抓取配置
├── src/
│   ├── data/
│   │   ├── schema.py       # Pydantic Schema 定义
│   │   └── pipeline.py     # ETL 管道（PipelineStep + DataPipeline）
│   ├── features/
│   │   └── transformer.py  # 自定义 sklearn Transformer
│   ├── training/
│   │   ├── trainer.py      # Trainer + Callback 系统
│   │   └── optimizer.py    # Optuna 超参搜索
│   ├── evaluation/
│   │   └── evaluator.py    # MetricsCalculator + CrossValidator + ReportGenerator
│   ├── models/
│   │   └── registry.py     # ModelRegistry（双格式版本管理）
│   ├── serving/
│   │   ├── app.py          # FastAPI 应用
│   │   ├── batcher.py      # DynamicBatcher
│   │   └── cache.py        # LRU 缓存层
│   ├── monitoring/
│   │   ├── metrics.py      # Prometheus 指标定义
│   │   └── drift.py        # 数据漂移检测（KS 检验）
│   └── ab_testing/
│       └── router.py       # 流量路由器 + 统计显著性检验
└── test/
    ├── test_data.py
    ├── test_features.py
    ├── test_training.py
    ├── test_evaluation.py
    ├── test_serving.py
    ├── test_monitoring.py
    └── test_ab_testing.py
```

---

## 📋 详细任务说明

### 任务 1：项目工程规范 [Day 01]

**要求：**

- `pyproject.toml` 必须包含：`[project]`、`[tool.ruff]`（select 含 E/F/I/N/UP）、`[tool.mypy]`（`disallow_untyped_defs = true`）
- 所有 `src/` 下的函数和方法**必须有类型注解**，用 `mypy` 严格检查
- `Makefile` 必须包含以下 target：
  ```makefile
  install  lint  format  test  train  evaluate  serve  all
  ```
- 验收命令：`make lint` 和 `make test` 必须全部通过，**零错误**

---

### 任务 2：数据验证与 ETL 管道 [Day 02]

**数据集：** 使用贷款申请数据，每条记录包含：
- `applicant_id: int`
- `annual_income: float`（必须 > 0）
- `debt_to_income: float`（范围 0~1）
- `credit_score: int`（范围 300~850）
- `employment_years: int`（≥ 0）
- `loan_amount: float`（必须 > 0）
- `loan_purpose: str`（枚举：`"mortgage"` / `"car"` / `"education"` / `"personal"`）
- `default_risk: str`（标签：`"low"` / `"medium"` / `"high"`）

**要求：**

1. 用 Pydantic 定义 `LoanApplication` Schema，使用 `Field` 和 `@field_validator` 实现所有字段约束
2. 实现至少 3 个 `PipelineStep` 子类：
   - `ValidationStep`：校验并过滤不合法记录，记录丢弃数量
   - `MissingValueStep`：中位数/众数填充缺失值
   - `OutlierClipStep`：基于 IQR 裁剪极端值
3. `DataPipeline.run()` 需使用 Python `logging` 模块记录每个 step 的输入/输出行数
4. 所有异常情况必须被捕获处理并写入 WARNING 级别日志（不允许使用 `print`）

---

### 任务 3：特征工程 Pipeline [Day 03]

**要求：**

1. 实现自定义 Transformer `DebtIncomeFeatureEngineer`，继承 `BaseEstimator` 和 `TransformerMixin`：
   - `fit` 阶段：学习 `annual_income` 的分位数边界
   - `transform` 阶段：生成衍生特征 `income_debt_ratio`（`annual_income / (loan_amount + 1)`）和 `credit_employment_score`（`credit_score * log(employment_years + 1)`）
2. 使用 `ColumnTransformer` 组合数值特征标准化、类别特征 One-Hot 编码和上述自定义 Transformer
3. 将 Transformer 和分类器封装在同一个 `sklearn.Pipeline` 中
4. **训练/推理一致性验证**：单元测试中必须验证 `pipeline.fit(X_train)` 后 `pipeline.transform(X_test)` 的输出形状与 `X_train` 一致

---

### 任务 4：实验配置与追踪 [Day 04]

**要求：**

1. 创建 `config/config.yaml`，包含以下配置节：
   ```yaml
   model:
     type: gradient_boosting  # 可切换: random_forest / logistic_regression
     n_estimators: 100
     max_depth: 5
   data:
     raw_path: data/raw/loans.csv
     test_size: 0.2
     seed: 42
   training:
     cv_folds: 5
     early_stopping_patience: 10
   mlflow:
     experiment_name: credit_risk_v1
   ```
2. 使用 `@hydra.main` 装饰训练入口函数
3. 每次训练运行必须通过 `mlflow.start_run()` 记录：
   - 所有 Hydra 配置参数（`mlflow.log_params`）
   - 训练集/验证集 accuracy、F1 macro、AUC（`mlflow.log_metrics`）
   - 混淆矩阵图（`mlflow.log_artifact`）
   - 最终模型文件（`mlflow.log_artifact`）
4. 命令行覆盖验证：运行 `python train.py model.n_estimators=200` 必须产生一条不同的 MLflow run

---

### 任务 5：训练框架 [Day 05]

**要求：**

1. 实现 `Trainer` 类，支持通过构造器注入 `Callback` 列表
2. 实现 `EarlyStopping` 回调：
   - 监控验证集 F1-score，连续 `patience` 轮无提升则设置 `trainer._should_stop = True`
   - 必须在 `on_epoch_end` 中实现
3. 实现 `ModelCheckpoint` 回调：
   - 每轮评估结束后，若验证集 F1 创历史最優，保存模型到指定路径
   - checkpoint 文件名格式：`checkpoint_epoch{n}_f1{score:.4f}.joblib`
4. `Trainer.fit()` 的训练摘要（每轮 loss 和 metrics 变化）必须通过 `logging` 输出，不允许 `print`

---

### 任务 6：自动化模型评估 [Day 06]

**要求：**

1. `MetricsCalculator.compute_all(y_true, y_pred, y_proba)` 必须返回字典，包含：
   - `accuracy`、`precision_macro`、`recall_macro`、`f1_macro`、`auc_roc`（多分类 OVR）
2. `CrossValidator` 封装 5-fold 交叉验证，使用固定 `random_state=42`，返回每折指标均值和标准差
3. `ReportGenerator.generate(model, X_test, y_test)` 需自动生成 Markdown 报告至 `reports/` 目录，包含：
   - 模型参数摘要
   - 各项指标表格
   - 混淆矩阵图（保存到 `reports/confusion_matrix.png` 并在 Markdown 中引用）
   - 特征重要性 Top-10 排名（如果模型支持）
4. 在 `Makefile` 的 `evaluate` target 中集成报告自动生成

---

### 任务 7：超参数优化 [Day 07]

**要求：**

1. 实现 `HyperparamOptimizer` 类，内部使用 Optuna 的 `create_study`
2. 搜索空间至少包含：
   - `n_estimators`：整数，50 ~ 500
   - `max_depth`：整数，3 ~ 15
   - `learning_rate`：浮点数，1e-4 ~ 1e-1（对数尺度）
   - `subsample`：浮点数，0.5 ~ 1.0
3. 使用 `MedianPruner` 剪枝策略（`n_startup_trials=5`）
4. 每次 trial 的结果必须同步写入 MLflow（作为嵌套 run）
5. 搜索完成后输出最佳参数，并用最佳参数重新训练最终模型
6. 在 `Makefile` 中添加 `optimize` target，运行 100 次 trial 的超参搜索

---

### 任务 8：模型序列化与版本管理 [Day 08]

**要求：**

1. `ModelRegistry` 需支持：
   - `register(model, version: str, metadata: dict)` — 保存 joblib + ONNX 双格式，记录元数据 JSON
   - `load(version: str, format: str = "joblib")` — 支持 `"joblib"` 和 `"onnx"` 两种格式加载
   - `list_versions()` — 返回所有版本的元数据列表（含精度、注册时间、格式路径）
   - `get_latest()` — 返回按注册时间最新的版本信息
2. 元数据 JSON 格式示例：
   ```json
   {
     "version": "v1.2.0",
     "registered_at": "2025-01-15T10:30:00",
     "accuracy": 0.921,
     "f1_macro": 0.887,
     "joblib_path": "models/v1.2.0/model.joblib",
     "onnx_path": "models/v1.2.0/model.onnx"
   }
   ```
3. 单元测试必须验证：ONNX 导出的模型预测结果与 sklearn 原始模型预测结果一致（误差 < 1%）

---

### 任务 9：REST API 服务 [Day 09]

**要求：**

1. 实现 FastAPI 应用，包含以下端点：

   | 端点 | 方法 | 功能 |
   |------|------|------|
   | `/health` | GET | 健康检查，返回服务状态、模型版本、加载时间 |
   | `/api/v1/predict` | POST | 单条预测，含置信度 |
   | `/api/v1/predict/batch` | POST | 批量预测（最多 100 条） |
   | `/api/v1/model/info` | GET | 返回当前加载的模型版本元数据 |
   | `/metrics` | GET | Prometheus 指标端点（见任务 12） |

2. 请求/响应模型使用 Pydantic 定义，必须包含完整字段约束和 `description`
3. 错误响应统一格式：`{"error": "错误描述", "code": 422}`
4. 服务启动时从 `ModelRegistry.get_latest()` 加载最新模型

---

### 任务 10：容器化部署 [Day 10]

**要求：**

1. `Dockerfile` 必须使用多阶段构建：
   - `builder` 阶段：安装依赖
   - `runtime` 阶段：仅复制运行时需要的文件，不包含测试代码和开发依赖
   - 最终镜像大小必须 < 1GB（可使用 `python:3.11-slim` 基础镜像）
2. `docker-compose.yml` 必须编排以下三个服务：
   ```yaml
   services:
     api:       # 信用风险评估 API 服务，端口 8000
     prometheus: # Prometheus 数据采集，端口 9090
     grafana:   # Grafana 可视化面板，端口 3000
   ```
3. API 服务的 `volumes` 挂载 `./models` 目录，保证容器重启后模型持久化
4. 提供 `prometheus/prometheus.yml` 配置，正确配置 scrape endpoint 为 `api:8000/metrics`

---

### 任务 11：性能优化 [Day 11]

**要求：**

1. **ONNX Runtime 推理**：API 服务在生产模式下（`ENV=production`）必须使用 ONNX Runtime 进行推理，而非 sklearn 原生推理
2. **LRU 缓存**：为单条预测接口实现缓存，缓存 key 为特征向量的 MD5 hash，`maxsize=1000`
3. **动态批处理**：在 `batcher.py` 中实现 `DynamicBatcher`：
   - `max_batch_size=32`，`max_wait_ms=10`
   - 使用 `asyncio` 实现请求聚合，批量送入 ONNX Runtime 推理
4. **性能基准测试**：在 `test/` 中添加一个 benchmark 测试，验证：
   - 单条 ONNX 推理延迟 < 10ms（P99）
   - 批量推理（batch=32）的吞吐量 > 单条推理吞吐量的 5 倍

---

### 任务 12：监控与告警 [Day 12]

**要求：**

在 `src/monitoring/metrics.py` 中定义以下 Prometheus 指标：

| 指标名 | 类型 | 说明 |
|--------|------|------|
| `prediction_total` | Counter | 总预测次数，带 `model_version` 和 `risk_level` label |
| `prediction_latency_seconds` | Histogram | 预测延迟分布（buckets: 0.001~1.0） |
| `prediction_error_total` | Counter | 预测异常次数 |
| `model_accuracy` | Gauge | 当前模型在监控窗口内的准确率（滑动更新） |
| `drift_score` | Gauge | 当前数据漂移分数（KS statistic），带 `feature_name` label |

**数据漂移检测（`src/monitoring/drift.py`）：**

- 实现 `DriftDetector` 类，构造时接收训练集的参考特征分布（`reference_data`）
- `detect(current_data)` 方法对每个数值特征做 KS 检验，p-value < 0.05 时记录 WARNING 日志并更新 `drift_score` gauge
- 每收到 100 条预测请求后自动触发一次漂移检测

---

### 任务 13：CI/CD 流水线 [Day 13]

在 `.github/workflows/ci.yml` 中实现完整的 CI/CD 流水线：

```
on: [push, pull_request]

jobs:
  code-quality:   # ruff lint + mypy 静态检查
  unit-tests:     # pytest（需通过 100%）
  model-quality:  # 训练评估 + 质量门控（accuracy ≥ 0.88）
  build-image:    # 构建 Docker 镜像（needs: model-quality）
```

**模型质量门控要求：**

- 使用小型数据集（500 条）快速训练，评估 F1 macro
- 若 F1 macro < 0.85，`exit 1` 阻断流水线，不进行后续构建
- 将 `metrics.json`（`{"accuracy": ..., "f1_macro": ...}`）作为 GitHub Actions Artifact 上传，用于审计

---

### 任务 14：A/B Testing 框架 [Day 14]

**要求：**

1. 实现 `ABRouter` 类：
   - 支持同时管理多个模型版本（如 `model_v1`、`model_v2`）
   - 基于 `user_id` 的哈希取模实现**用户粒度的稳定路由**（同一用户始终落在同一组）
   - 支持动态配置各版本流量权重（config-driven，不需重启服务）
2. 实现 `ExperimentAnalyzer` 类：
   - `collect(model_version, outcome: bool)` — 收集实验结果（success/failure）
   - `is_significant(alpha=0.05)` — 执行卡方检验，返回是否达到统计显著
   - `get_report()` — 输出当前实验状态报告（各组样本量、转化率、P-value）
3. A/B Testing 路由必须集成到 `/api/v1/predict` 端点：
   - 请求头中携带 `X-User-Id` 时，使用用户稳定路由
   - 每次预测结果（假设 `"low"` 风险为 positive outcome）写入 `ExperimentAnalyzer`
4. 新增端点 `/api/v1/experiment/report`，调用 `ExperimentAnalyzer.get_report()` 返回当前实验状态

---

## ✅ 验收标准

### 🔴 必须通过（不通过不得分）

```bash
# 1. 代码质量（Day 01）
make lint        # ruff + mypy 零错误

# 2. 单元测试（全课程）
make test        # 所有 test/ 下测试通过，覆盖率 ≥ 80%

# 3. 端到端流水线（Day 02-08）
make train       # 完整训练 + 评估 + 注册，在 reports/ 生成报告

# 4. 服务启动（Day 09-10）
docker-compose up -d
curl http://localhost:8000/health
# 返回: {"status": "healthy", "model_version": "v1.x.x", ...}

# 5. 预测功能（Day 09）
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user_12345" \
  -d '{
    "applicant_id": 1001,
    "annual_income": 85000.0,
    "debt_to_income": 0.32,
    "credit_score": 720,
    "employment_years": 5,
    "loan_amount": 25000.0,
    "loan_purpose": "car"
  }'
# 返回: {"prediction": "low", "confidence": {"low": 0.72, "medium": 0.20, "high": 0.08}, "model_version": "v1.x.x", "latency_ms": 3.4}

# 6. 批量预测（Day 09/11）
curl -X POST http://localhost:8000/api/v1/predict/batch \
  -H "Content-Type: application/json" \
  -d '{"requests": [...]}'

# 7. 监控指标（Day 12）
curl http://localhost:8000/metrics
# 必须包含 prediction_total, prediction_latency_seconds 等

# 8. A/B 实验报告（Day 14）
curl http://localhost:8000/api/v1/experiment/report
```

### 🟡 高质量加分项

| 加分项 | 对应知识 | 分值 |
|--------|---------|------|
| MLflow UI 展示多次 Optuna trial 对比图 | Day 04/07 | +10 |
| Grafana 看板包含延迟 P99 和漂移分数面板 | Day 12 | +10 |
| CI/CD 中加入 Docker image 安全扫描（trivy） | Day 13 | +5 |
| 实现 `GET /api/v1/model/rollback?version=v1.0.0` 一键回滚 | Day 08/09 | +10 |
| 用 Locust 编写压测脚本，输出 QPS/P99 报告 | Day 11 | +10 |
| 实现 Multi-Armed Bandit 替换静态 A/B 路由 | Day 14 | +15 |

---

## 📦 提交要求

1. **代码仓库**：推送到 GitHub 仓库，README.md 包含架构图（Mermaid 绘制）和快速启动指南
2. **评估报告**：`reports/` 目录下包含最终模型的 Markdown 评估报告和混淆矩阵图
3. **MLflow 截图**：提交 MLflow UI 中 Optuna 超参搜索的实验对比截图
4. **验收录屏**（可选）：录制一段从 `docker-compose up` 到成功预测并查看 Prometheus 指标的操作视频

---

## 💡 实现提示

> [!TIP]
> **推荐开发顺序**：按照 Day 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 → 11 → 12 → 13 → 14 逐步集成。每完成一个模块就写对应的单元测试，确保 `make test` 始终保持绿色。

> [!NOTE]
> **数据生成**：可以使用 `sklearn.datasets.make_classification` 或 Faker 库生成贷款申请模拟数据，不需要真实数据集。建议生成 5000 条样本，类别比例约为 low:medium:high = 5:3:2。

> [!WARNING]
> **常见陷阱**：ONNX 导出时需要传入与训练数据相同 dtype 的样本（`np.float32`），sklearn Pipeline 中的 ColumnTransformer 输出需要通过 `set_output(transform="pandas")` 或手动命名特征列，否则 ONNX 导出会失败。

> [!IMPORTANT]
> **A/B 用户稳定性**：使用 `hashlib.md5(f"{user_id}:{experiment_salt}".encode()).hexdigest()` 转成整数后取模，而非 `random.choices()`，确保同一用户在整个实验期间始终路由到同一个模型。
