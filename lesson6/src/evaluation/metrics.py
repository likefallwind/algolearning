"""评估指标模块。"""

from __future__ import annotations

import numpy as np


class MetricsCalculator:
    """多指标评估器。

    支持指标: accuracy, precision, recall, f1, auc

    使用示例:
        calc = MetricsCalculator()
        results = calc.compute_all(y_true, y_pred, y_prob)
    """

    def accuracy(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """计算准确率。"""
        # TODO: 实现
        raise NotImplementedError

    def precision(
        self, y_true: np.ndarray, y_pred: np.ndarray, average: str = "weighted"
    ) -> float:
        """计算精确率。"""
        # TODO: 实现
        raise NotImplementedError

    def recall(
        self, y_true: np.ndarray, y_pred: np.ndarray, average: str = "weighted"
    ) -> float:
        """计算召回率。"""
        # TODO: 实现
        raise NotImplementedError

    def f1(
        self, y_true: np.ndarray, y_pred: np.ndarray, average: str = "weighted"
    ) -> float:
        """计算 F1 分数。"""
        # TODO: 实现
        raise NotImplementedError

    def compute_all(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
    ) -> dict[str, float]:
        """计算所有指标。

        Returns:
            包含所有指标的字典
        """
        # TODO: 实现
        raise NotImplementedError
