"""Day 14 测试 - A/B Testing。"""

from collections import Counter

import pytest

from ab_testing.router import ABCollector, SignificanceAnalyzer, TrafficRouter


class TestTrafficRouter:
    def test_basic_routing(self) -> None:
        models = {"v1": "model_a", "v2": "model_b"}
        weights = {"v1": 0.5, "v2": 0.5}
        router = TrafficRouter(models, weights)
        name, model = router.route()
        assert name in ("v1", "v2")

    def test_weight_distribution(self) -> None:
        """测试流量分配大致符合权重比例。"""
        models = {"v1": "model_a", "v2": "model_b"}
        weights = {"v1": 0.8, "v2": 0.2}
        router = TrafficRouter(models, weights)
        counts: Counter[str] = Counter()
        for _ in range(1000):
            name, _ = router.route()
            counts[name] += 1
        # v1 应该占 ~80%
        ratio = counts["v1"] / 1000
        assert 0.7 < ratio < 0.9

    def test_update_weights(self) -> None:
        models = {"v1": "model_a", "v2": "model_b"}
        weights = {"v1": 1.0, "v2": 0.0}
        router = TrafficRouter(models, weights)
        name, _ = router.route()
        assert name == "v1"
        router.update_weights({"v1": 0.0, "v2": 1.0})
        name, _ = router.route()
        assert name == "v2"


class TestABCollector:
    def test_record_and_summary(self) -> None:
        collector = ABCollector()
        collector.record("v1", prediction=1, actual=1, latency=0.01)
        collector.record("v1", prediction=0, actual=1, latency=0.02)
        collector.record("v2", prediction=1, actual=1, latency=0.015)
        summary = collector.get_summary()
        assert "v1" in summary
        assert "v2" in summary
        assert summary["v1"]["total"] == 2


class TestSignificanceAnalyzer:
    def test_significant_difference(self) -> None:
        result = SignificanceAnalyzer.is_significant(
            control_successes=600, control_total=1000,
            treatment_successes=700, treatment_total=1000,
        )
        assert result["is_significant"] is True

    def test_no_significant_difference(self) -> None:
        result = SignificanceAnalyzer.is_significant(
            control_successes=500, control_total=1000,
            treatment_successes=505, treatment_total=1000,
        )
        assert result["is_significant"] is False
