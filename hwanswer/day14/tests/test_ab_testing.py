"""Day 14 测试 - A/B Testing。

测试三个核心组件：
- TrafficRouter: 基于权重的流量路由，验证分配比例和动态更新
- ABCollector: 指标收集器，验证记录和汇总功能
- SignificanceAnalyzer: 卡方检验，验证显著/不显著两种场景
"""

from collections import Counter

import pytest

from ab_testing.router import ABCollector, SignificanceAnalyzer, TrafficRouter


class TestTrafficRouter:
    """测试基于权重的流量路由器。"""

    def test_basic_routing(self) -> None:
        """路由返回的模型名应在注册的模型列表中。"""
        models = {"v1": "model_a", "v2": "model_b"}
        weights = {"v1": 0.5, "v2": 0.5}
        router = TrafficRouter(models, weights)
        name, model = router.route()
        assert name in ("v1", "v2")

    def test_weight_distribution(self) -> None:
        """权重 80/20 分配 1000 次请求，v1 的比例应在 70%-90% 之间。
        允许一定的随机波动，但大体符合预设权重。"""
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
        """初始权重 v1=100%，路由必定选 v1；
        更新为 v2=100% 后，路由必定选 v2。"""
        models = {"v1": "model_a", "v2": "model_b"}
        weights = {"v1": 1.0, "v2": 0.0}
        router = TrafficRouter(models, weights)
        name, _ = router.route()
        assert name == "v1"
        router.update_weights({"v1": 0.0, "v2": 1.0})
        name, _ = router.route()
        assert name == "v2"


class TestABCollector:
    """测试 A/B 测试指标收集器。"""

    def test_record_and_summary(self) -> None:
        """记录 v1 两条、v2 一条后，汇总应包含两个版本且 v1 的 total 为 2。"""
        collector = ABCollector()
        collector.record("v1", prediction=1, actual=1, latency=0.01)
        collector.record("v1", prediction=0, actual=1, latency=0.02)
        collector.record("v2", prediction=1, actual=1, latency=0.015)
        summary = collector.get_summary()
        assert "v1" in summary
        assert "v2" in summary
        assert summary["v1"]["total"] == 2


class TestSignificanceAnalyzer:
    """测试统计显著性分析器（卡方检验）。"""

    def test_significant_difference(self) -> None:
        """对照组 60% vs 实验组 70% 成功率（各 1000 样本），差异应显著。"""
        result = SignificanceAnalyzer.is_significant(
            control_successes=600, control_total=1000,
            treatment_successes=700, treatment_total=1000,
        )
        assert result["is_significant"] is True

    def test_no_significant_difference(self) -> None:
        """对照组 50% vs 实验组 50.5% 成功率（各 1000 样本），差异微小，不显著。"""
        result = SignificanceAnalyzer.is_significant(
            control_successes=500, control_total=1000,
            treatment_successes=505, treatment_total=1000,
        )
        assert result["is_significant"] is False
