# 第 12 节：监控与告警

## 学习目标

能为上线后的模型建立可观测性，并发现服务异常和数据分布变化。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. Prometheus 指标

服务指标回答系统是否健康，漂移指标回答数据是否还像训练时。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. 数据漂移检测

Prometheus 指标要稳定命名，并控制 label 维度。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 模型服务告警

告警阈值需要结合业务容忍度和历史基线。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：定义模型服务指标和漂移检测器，为预测量、延迟、准确率和输入分布建立监控基础。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 监控只看服务存活，不看模型输入和输出质量。
- label 维度过高导致指标系统压力过大。

## 本节工程要点速记

- 服务指标回答系统是否健康，漂移指标回答数据是否还像训练时。
- Prometheus 指标要稳定命名，并控制 label 维度。
- 告警阈值需要结合业务容忍度和历史基线。

## 详细讲解

### 学习目标

构建模型监控系统，掌握 Prometheus 指标采集、Grafana 仪表盘、数据漂移检测。

---

### 知识讲解

### 1. 为什么需要模型监控？

软件工程界有一句俗话："部署上线不是结束，而只是噩梦的开始。" 传统软件只要代码不改，通常功能不变；但机器学习系统不同，模型上线后，其性能会随着真实世界数据的变迁而隐式 **衰减（Model Decay 或 Model Drift）**，由于这种衰减通常不会引发报错，因此更加危险：

- **数据漂移 (Data Drift/Covariate Shift)**：输入特征的统计分布发生了变化。例如，由于营销活动，原本以年轻用户为主的系统，突然涌入了大量老年用户，导致特征分布改变，模型在未见过的分布上表现变差。
- **概念漂移 (Concept Drift)**：特征与目标标签之间的映射关系发生了本质改变。例如，疫情前用户对旅游产品的偏好（特征）往往对应高购买转化（标签），而在疫情期间，这种关联关系被打破了。
- **系统层面的退化 (System Degradation)**：例如 API 响应时间由于业务量增加而逐渐变慢、模型加载导致内存泄漏、依赖的外部服务超时等。
- **预测质量的下降**：如果模型输出的置信度不断下降，或者某一类的预测比例突增，均暗示模型正在失效。

因此，建立覆盖系统性能与数据质量的立体监控体系，是应对上述衰减的核心手段。

### 2. Prometheus 指标

**Prometheus 与指标类型**：Prometheus 是云原生时代最流行的开源监控告警系统。它采用 Pull 机制，通过 HTTP 定期拉取服务暴露的指标数据。为了全面监控模型服务，我们需要了解 Prometheus 的核心指标类型：
- **Counter (计数器)**：只增不减的指标。适用于记录累计发生次数，如"总预测请求量"、"总错误数"。结合 `rate()` 函数可以轻松算出 QPS。
- **Gauge (仪表盘)**：可增可减的瞬时指标。适用于记录随时波动的值，如"当前时刻的内存使用率"、"最新的模型精度"、"当前队列中的请求数"。
- **Histogram (直方图)**：用于将多次观察结果放入预定义的大小桶（Buckets）中，特别擅长分析数据的分布。在 ML 系统中，极度重要，常用于记录"预测延迟（Latency）"分布，以便观察 P95 或 P99 延迟，或者观察"模型输出分数（Scores）"的分布区间。

```python
from prometheus_client import Counter, Histogram, Gauge

PREDICTION_COUNT = Counter("prediction_total", "Total predictions", ["model_version"])
PREDICTION_LATENCY = Histogram("prediction_latency_seconds", "Prediction latency")
MODEL_ACCURACY = Gauge("model_accuracy", "Current model accuracy")
```

### 3. 数据漂移检测

**数据漂移检测原理**：除了实时监控系统指标外，我们还需要通过统计检验手段，定期对比当前线上产生的"新数据（Current Data）"与当时训练模型时的"基准数据（Reference Data）"的分布差异，从而发现系统隐患。
在单变量数值特征的偏移检测中，最常用的是 **KS 检验 (Kolmogorov-Smirnov Test)**：
- **原理**：KS 检验比较两个经验累积分布函数 (CDF) 之间的最大差距（即 KS Statistic）。若距离过大，说明两份数据可能不属于同一分布。
- **P-Value 解读**：检验函数会返回一个 `p_value`。在统计学中，若 `p_value` 小于预设的显著性水平（通常为 0.05），则我们拒绝"两组数据来自同一分布"的零假设，认定发生了显著的数据漂移。此时系统应当触发告警，提示运维和算法人员可能需要重新训练模型了。

```python
from scipy.stats import ks_2samp

def detect_drift(reference_data, current_data, threshold=0.05):
    """KS 检验检测分布变化。"""
    statistic, p_value = ks_2samp(reference_data, current_data)
    return p_value < threshold  # True 表示检测到漂移
```

---

### 补充阅读

### 可观测性的三大支柱

现代系统监控不仅仅是"看指标"，而是**可观测性（Observability）**的完整体系：

| 支柱 | 工具 | 解决的问题 |
|------|------|-----------|
| **指标（Metrics）** | Prometheus, Datadog | "系统现在怎么样？" |
| **日志（Logs）** | ELK Stack, Loki | "出了什么问题？" |
| **追踪（Traces）** | Jaeger, Zipkin | "请求经过了哪些环节？" |

ML 系统还需要第四个支柱：**数据监控**——输入数据分布是否在预期范围内。

推荐阅读：
- [Google SRE Book](https://sre.google/sre-book/monitoring-distributed-systems/) — 监控的圣经
- [OpenTelemetry](https://opentelemetry.io/) — 统一的可观测性标准

### ML 监控的特殊挑战

传统软件监控关注的是"代码有没有 Bug"，ML 监控还要关注：
- **数据漂移**：输入分布变化（如用户画像变化）
- **概念漂移**：特征和标签的关系变化（如疫情改变消费习惯）
- **模型退化**：上线一段时间后效果逐渐下降
- **反馈延迟**：有些场景下真实标签要几周后才能获得

推荐阅读：
- [Evidently AI](https://www.evidentlyai.com/) — 开源的 ML 监控和数据质量工具
- [NannyML](https://www.nannyml.com/) — 无需真实标签的性能估计工具
- [Whylogs](https://whylabs.ai/whylogs) — 轻量级数据日志库

### PSI 和 KS 检验的直觉

- **KS 检验（Kolmogorov-Smirnov）**：比较两个分布的最大差距点，p-value 小于阈值表示分布不同
- **PSI（Population Stability Index）**：将数据分桶后，比较每个桶中两个分布的比例变化

PSI 更稳定，适合生产监控；KS 更灵敏，适合严格的统计检验。

推荐阅读：
- [PSI 原理详解](https://mwburke.github.io/data%20science/2018/04/29/population-stability-index.html) — 含数学推导和代码

---

### 参考资源

- [Prometheus Python Client](https://github.com/prometheus/client_python)
- [Grafana 文档](https://grafana.com/docs/)
