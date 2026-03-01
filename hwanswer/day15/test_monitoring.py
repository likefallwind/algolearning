"""Day 15 大作业 - 测试：监控与数据漂移检测 (Day 12)。

测试范围：
- Prometheus 指标定义：Counter / Histogram / Gauge 的类型与标签
- DriftDetector：KS 检验的漂移判定（同分布 vs 不同分布）
- 自动触发机制：每 100 条预测后触发一次漂移检测

验收要点：
- 同分布数据不触发漂移告警（p-value > 0.05）
- 均值相差 5σ 的数据必须触发漂移告警（p-value < 0.05）
- drift_score gauge 在漂移发生时被正确更新
- 所有必须指标名存在于 Prometheus registry 中
"""

import numpy as np
import pytest

from monitoring.drift import DriftDetector
from monitoring.metrics import (
    DRIFT_SCORE,
    MODEL_ACCURACY,
    PREDICTION_COUNT,
    PREDICTION_ERROR_TOTAL,
    PREDICTION_LATENCY,
)


# ──────────────────────────────────────────────
# Prometheus 指标定义测试
# ──────────────────────────────────────────────

class TestPrometheusMetrics:
    """验证所有必须 Prometheus 指标已正确定义。"""

    def test_prediction_count_is_counter(self) -> None:
        """PREDICTION_COUNT 必须是 Counter 类型（支持 labels 和 inc() 方法）。"""
        from prometheus_client import Counter
        assert isinstance(PREDICTION_COUNT, Counter)

    def test_prediction_latency_is_histogram(self) -> None:
        """PREDICTION_LATENCY 必须是 Histogram 类型（支持 observe() 方法）。"""
        from prometheus_client import Histogram
        assert isinstance(PREDICTION_LATENCY, Histogram)

    def test_model_accuracy_is_gauge(self) -> None:
        """MODEL_ACCURACY 必须是 Gauge 类型（支持 set() 方法）。"""
        from prometheus_client import Gauge
        assert isinstance(MODEL_ACCURACY, Gauge)

    def test_prediction_error_total_is_counter(self) -> None:
        """PREDICTION_ERROR_TOTAL 必须是 Counter 类型。"""
        from prometheus_client import Counter
        assert isinstance(PREDICTION_ERROR_TOTAL, Counter)

    def test_drift_score_is_gauge(self) -> None:
        """DRIFT_SCORE 必须是 Gauge 类型（支持带 labels 的 set()）。"""
        from prometheus_client import Gauge
        assert isinstance(DRIFT_SCORE, Gauge)

    def test_prediction_count_has_labels(self) -> None:
        """PREDICTION_COUNT 必须具有 model_version 和 risk_level 两个 label。"""
        # 调用带 labels 的方式不报错即可
        PREDICTION_COUNT.labels(model_version="v1.0.0", risk_level="low").inc()

    def test_prediction_latency_observes_value(self) -> None:
        """PREDICTION_LATENCY.observe() 应能记录任意正数延迟。"""
        PREDICTION_LATENCY.observe(0.005)  # 5ms，不应抛出异常

    def test_model_accuracy_set_value(self) -> None:
        """MODEL_ACCURACY.set() 应能设置 [0, 1] 范围内的值。"""
        MODEL_ACCURACY.set(0.923)  # 不应抛出异常

    def test_drift_score_has_feature_label(self) -> None:
        """DRIFT_SCORE 必须支持 feature_name label。"""
        DRIFT_SCORE.labels(feature_name="annual_income").set(0.03)


# ──────────────────────────────────────────────
# DriftDetector KS 检验测试
# ──────────────────────────────────────────────

class TestDriftDetector:
    """测试数据漂移检测器的 KS 检验逻辑。"""

    @pytest.fixture
    def reference_data(self) -> np.ndarray:
        """参考数据：来自 N(0,1) 的 1000 条 4 维数据。"""
        np.random.seed(42)
        return np.random.normal(0, 1, (1000, 4))

    def test_no_drift_same_distribution(self, reference_data: np.ndarray) -> None:
        """当前数据与参考数据同分布，KS 检验不应判定为漂移（p-value > 0.05）。"""
        np.random.seed(100)
        current_data = np.random.normal(0, 1, (500, 4))
        detector = DriftDetector(reference_data=reference_data, threshold=0.05)
        result = detector.detect(current_data)
        assert not result["is_drifted"], \
            f"同分布数据不应被判定为漂移，但 KS statistic = {result.get('ks_statistics')}"

    def test_drift_detected_different_mean(self, reference_data: np.ndarray) -> None:
        """均值相差 5σ 的数据，KS 检验必须检测到漂移（p-value < 0.05）。"""
        np.random.seed(100)
        current_data = np.random.normal(5, 1, (500, 4))  # 均值偏移 5σ
        detector = DriftDetector(reference_data=reference_data, threshold=0.05)
        result = detector.detect(current_data)
        assert result["is_drifted"], "均值相差 5σ 的数据必须被检测为漂移"

    def test_drift_detected_different_std(self, reference_data: np.ndarray) -> None:
        """方差大幅变化（σ 从 1 变为 5）时，KS 检验必须检测到漂移。"""
        np.random.seed(100)
        current_data = np.random.normal(0, 5, (500, 4))  # 标准差 x5
        detector = DriftDetector(reference_data=reference_data, threshold=0.05)
        result = detector.detect(current_data)
        assert result["is_drifted"]

    def test_result_contains_feature_statistics(self, reference_data: np.ndarray) -> None:
        """detect() 的返回字典应包含每个特征的 KS 统计量。"""
        np.random.seed(100)
        current_data = np.random.normal(0, 1, (200, 4))
        detector = DriftDetector(reference_data=reference_data)
        result = detector.detect(current_data)
        assert "ks_statistics" in result
        assert len(result["ks_statistics"]) == 4  # 4 个特征

    def test_result_contains_pvalues(self, reference_data: np.ndarray) -> None:
        """detect() 的返回字典应包含每个特征的 p-value。"""
        np.random.seed(100)
        current_data = np.random.normal(0, 1, (200, 4))
        detector = DriftDetector(reference_data=reference_data)
        result = detector.detect(current_data)
        assert "p_values" in result
        assert all(0.0 <= p <= 1.0 for p in result["p_values"])

    def test_updates_prometheus_gauge_on_drift(self, reference_data: np.ndarray) -> None:
        """漂移发生时，DriftDetector 应更新 DRIFT_SCORE gauge（不应抛出异常）。"""
        np.random.seed(100)
        current_data = np.random.normal(5, 1, (200, 4))
        detector = DriftDetector(
            reference_data=reference_data,
            threshold=0.05,
            feature_names=["f0", "f1", "f2", "f3"],
        )
        # 只要不抛出异常，gauge 更新被视为成功
        result = detector.detect(current_data)
        assert result["is_drifted"]


# ──────────────────────────────────────────────
# 自动触发机制测试
# ──────────────────────────────────────────────

class TestDriftTrigger:
    """测试: 每 100 条预测后自动触发漂移检测。"""

    def test_trigger_called_every_100_predictions(self) -> None:
        """模拟 250 条请求，触发次数应为 2（第 100 条和第 200 条触发）。"""
        trigger_count = {"n": 0}

        def fake_detect(data: np.ndarray) -> dict:
            trigger_count["n"] += 1
            return {"is_drifted": False, "ks_statistics": [], "p_values": []}

        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 4))
        detector = DriftDetector(
            reference_data=reference,
            threshold=0.05,
            trigger_interval=100,
        )
        detector.detect = fake_detect  # type: ignore[method-assign]

        for _ in range(250):
            sample = np.random.normal(0, 1, (1, 4))
            detector.on_prediction(sample)

        assert trigger_count["n"] == 2, \
            f"250 条请求应触发 2 次漂移检测，实际触发 {trigger_count['n']} 次"

    def test_no_trigger_before_100_predictions(self) -> None:
        """前 99 条请求不应触发任何漂移检测。"""
        trigger_count = {"n": 0}

        def fake_detect(data: np.ndarray) -> dict:
            trigger_count["n"] += 1
            return {"is_drifted": False, "ks_statistics": [], "p_values": []}

        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 4))
        detector = DriftDetector(
            reference_data=reference,
            threshold=0.05,
            trigger_interval=100,
        )
        detector.detect = fake_detect  # type: ignore[method-assign]

        for _ in range(99):
            sample = np.random.normal(0, 1, (1, 4))
            detector.on_prediction(sample)

        assert trigger_count["n"] == 0
