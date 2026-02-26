# Day 12: 监控与告警 📡

## 🎯 学习目标

构建模型监控系统，掌握 Prometheus 指标采集、Grafana 仪表盘、数据漂移检测。

---

## 📚 知识讲解

### 1. 为什么需要模型监控？

模型上线后，性能会随时间 **衰减（Model Decay）**：
- **数据漂移**：输入数据分布变化（如用户行为改变）
- **概念漂移**：特征与标签的关系变化
- **系统退化**：延迟增高、内存泄漏

### 2. Prometheus 指标

```python
from prometheus_client import Counter, Histogram, Gauge

PREDICTION_COUNT = Counter("prediction_total", "Total predictions", ["model_version"])
PREDICTION_LATENCY = Histogram("prediction_latency_seconds", "Prediction latency")
MODEL_ACCURACY = Gauge("model_accuracy", "Current model accuracy")
```

### 3. 数据漂移检测

```python
from scipy.stats import ks_2samp

def detect_drift(reference_data, current_data, threshold=0.05):
    """KS 检验检测分布变化。"""
    statistic, p_value = ks_2samp(reference_data, current_data)
    return p_value < threshold  # True 表示检测到漂移
```

---

## 📝 作业要求

#### 1. `src/monitoring/metrics.py` — Prometheus 指标定义
#### 2. `src/monitoring/drift.py` — 数据漂移检测器
#### 3. `docker-compose.yml` — Prometheus + Grafana 部署
#### 4. `grafana/dashboard.json` — Grafana 仪表盘配置

---

## ✅ 验收标准

```bash
make install && make lint && make test
docker-compose up -d  # 启动监控栈
# 访问 Grafana: http://localhost:3000
```
---

## 📖 补充阅读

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

## 📖 参考资源

- [Prometheus Python Client](https://github.com/prometheus/client_python)
- [Grafana 文档](https://grafana.com/docs/)
