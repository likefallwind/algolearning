"""实验运行器模块。"""

from __future__ import annotations

from typing import Any

from experiment.config import ExperimentConfig
from experiment.tracker import ExperimentTracker


class ExperimentRunner:
    """整合配置+追踪的实验运行器。

    负责编排完整的实验流程：
    加载配置 → 设置种子 → 加载数据 → 训练 → 评估 → 记录
    """

    def __init__(self, config: ExperimentConfig, tracker: ExperimentTracker) -> None:
        # TODO: 实现初始化
        raise NotImplementedError("请实现 __init__")

    def run(self, run_name: str | None = None) -> dict[str, float]:
        """运行一次完整实验。

        流程:
        1. 开始追踪
        2. 记录配置参数
        3. 设置随机种子
        4. 加载并分割数据
        5. 训练模型
        6. 评估模型
        7. 记录评估指标
        8. 结束追踪

        Args:
            run_name: 实验运行名称

        Returns:
            评估指标字典
        """
        # TODO: 实现完整实验流程
        raise NotImplementedError("请实现 run")

    @staticmethod
    def set_seed(seed: int) -> None:
        """设置随机种子以保证可复现性。"""
        # TODO: 设置 random, numpy 等的种子
        raise NotImplementedError("请实现 set_seed")
