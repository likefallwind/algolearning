"""Prometheus 指标模块。"""

from prometheus_client import Counter, Gauge, Histogram

# 预测总数（按模型版本分组）
PREDICTION_COUNT = Counter(
    "prediction_total", "Total predictions", ["model_version"]
)

# 预测延迟分布
PREDICTION_LATENCY = Histogram(
    "prediction_latency_seconds", "Prediction latency"
)

# 当前模型准确率
MODEL_ACCURACY = Gauge("model_accuracy", "Current model accuracy")
