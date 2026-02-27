"""A/B Testing 模块：流量路由器、指标收集器和统计分析器。"""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Any

from scipy.stats import chi2_contingency


class TrafficRouter:
    """基于权重的流量路由器。"""

    def __init__(
        self, models: dict[str, Any], weights: dict[str, float]
    ) -> None:
        self.models = models
        self.weights = weights

    def route(self, request_id: str | None = None) -> tuple[str, Any]:
        """根据权重随机选择模型。"""
        model_name = random.choices(  # noqa: S311
            list(self.weights.keys()),
            weights=list(self.weights.values()),
        )[0]
        return model_name, self.models[model_name]

    def update_weights(self, weights: dict[str, float]) -> None:
        """动态更新流量权重。"""
        self.weights = weights


class ABCollector:
    """A/B 测试指标收集器。"""

    def __init__(self) -> None:
        self._records: dict[str, list[dict[str, Any]]] = defaultdict(list)

    def record(
        self,
        model_name: str,
        prediction: int,
        actual: int | None = None,
        latency: float = 0.0,
    ) -> None:
        """记录一次预测结果。"""
        self._records[model_name].append({
            "prediction": prediction,
            "actual": actual,
            "latency": latency,
        })

    def get_summary(self) -> dict[str, dict[str, float]]:
        """返回各版本的汇总统计。"""
        summary: dict[str, dict[str, float]] = {}
        for name, records in self._records.items():
            total = len(records)
            correct = sum(
                1
                for r in records
                if r["actual"] is not None and r["prediction"] == r["actual"]
            )
            has_actual = sum(1 for r in records if r["actual"] is not None)
            avg_latency = (
                sum(r["latency"] for r in records) / total if total > 0 else 0.0
            )
            accuracy = correct / has_actual if has_actual > 0 else 0.0

            summary[name] = {
                "total": float(total),
                "accuracy": accuracy,
                "avg_latency": avg_latency,
            }
        return summary


class SignificanceAnalyzer:
    """统计显著性分析器。"""

    @staticmethod
    def is_significant(
        control_successes: int,
        control_total: int,
        treatment_successes: int,
        treatment_total: int,
        alpha: float = 0.05,
    ) -> dict[str, object]:
        """卡方检验判断两组差异是否显著。"""
        table = [
            [control_successes, control_total - control_successes],
            [treatment_successes, treatment_total - treatment_successes],
        ]
        _, p_value, _, _ = chi2_contingency(table)
        return {
            "is_significant": bool(p_value < alpha),
            "p_value": float(p_value),
            "alpha": alpha,
        }
