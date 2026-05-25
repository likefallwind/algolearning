"""模型评估指标模块。"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score


class MetricsCalculator:
    """标准化指标计算器。"""

    def __init__(self, average: str = "weighted") -> None:
        self.average = average

    def accuracy(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """计算准确率。"""
        return float(accuracy_score(y_true, y_pred))

    def precision(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """计算精确率。"""
        return float(precision_score(y_true, y_pred, average=self.average, zero_division=0))

    def recall(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """计算召回率。"""
        return float(recall_score(y_true, y_pred, average=self.average, zero_division=0))

    def f1(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """计算 F1 分数。"""
        return float(f1_score(y_true, y_pred, average=self.average, zero_division=0))

    def compute_all(
        self, y_true: np.ndarray, y_pred: np.ndarray
    ) -> dict[str, float]:
        """计算所有指标。"""
        return {
            "accuracy": self.accuracy(y_true, y_pred),
            "precision": self.precision(y_true, y_pred),
            "recall": self.recall(y_true, y_pred),
            "f1": self.f1(y_true, y_pred),
        }
