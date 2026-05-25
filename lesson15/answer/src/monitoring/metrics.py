from prometheus_client import Counter, Gauge, Histogram

PREDICTION_COUNT = Counter(
    "credit_risk_prediction_count",
    "Prediction count",
    ["model_version", "risk_level"],
)
PREDICTION_LATENCY = Histogram(
    "credit_risk_prediction_latency_seconds",
    "Prediction latency",
)
MODEL_ACCURACY = Gauge("credit_risk_model_accuracy", "Current model accuracy")
PREDICTION_ERROR_TOTAL = Counter(
    "credit_risk_prediction_error_total",
    "Prediction errors",
)
DRIFT_SCORE = Gauge(
    "credit_risk_drift_score",
    "Feature drift score",
    ["feature_name"],
)

