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

## 📖 参考资源

- [Prometheus Python Client](https://github.com/prometheus/client_python)
- [Grafana 文档](https://grafana.com/docs/)
