"""流量路由器模块。"""

from __future__ import annotations

import random
from typing import Any


class TrafficRouter:
    """基于权重的流量路由器。

    根据预设权重将请求分配到不同模型版本。

    Args:
        models: 模型字典 {"model_v1": model_obj, "model_v2": model_obj}
        weights: 权重字典 {"model_v1": 0.8, "model_v2": 0.2}，权重之和应为 1.0
    """

    def __init__(
        self, models: dict[str, Any], weights: dict[str, float]
    ) -> None:
        # TODO: 验证 weights 合法性，初始化路由器
        raise NotImplementedError("请实现 TrafficRouter.__init__")

    def route(self, request_id: str | None = None) -> tuple[str, Any]:
        """根据权重随机选择模型。

        Args:
            request_id: 可选的请求 ID（用于日志）

        Returns:
            (模型名称, 模型对象)
        """
        # TODO: 使用 random.choices 按权重选择
        raise NotImplementedError("请实现 TrafficRouter.route")

    def update_weights(self, weights: dict[str, float]) -> None:
        """更新流量权重（支持运行时动态调整）。"""
        # TODO: 验证并更新权重
        raise NotImplementedError("请实现 TrafficRouter.update_weights")


class ABCollector:
    """A/B 测试指标收集器。

    收集每个模型版本的预测结果和性能指标。
    """

    def __init__(self) -> None:
        # TODO: 初始化存储结构
        raise NotImplementedError("请实现 ABCollector.__init__")

    def record(
        self,
        model_name: str,
        prediction: int,
        actual: int | None = None,
        latency: float = 0.0,
    ) -> None:
        """记录一次预测。"""
        # TODO: 存储记录
        raise NotImplementedError("请实现 ABCollector.record")

    def get_summary(self) -> dict[str, dict[str, float]]:
        """获取各模型版本的汇总统计。

        Returns:
            {"model_v1": {"total": 100, "accuracy": 0.95, "avg_latency": 0.01}, ...}
        """
        # TODO: 计算汇总
        raise NotImplementedError("请实现 ABCollector.get_summary")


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
        """判断两组的差异是否具有统计显著性。

        使用卡方检验。

        Returns:
            {"is_significant": bool, "p_value": float, "alpha": float}
        """
        # TODO: 使用 scipy.stats.chi2_contingency
        raise NotImplementedError("请实现 SignificanceAnalyzer.is_significant")
