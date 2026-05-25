"""交叉验证包装模块。"""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.model_selection import KFold, cross_validate


class CrossValidator:
    """K-Fold 交叉验证包装器。"""

    def __init__(
        self, n_folds: int = 5, shuffle: bool = True, random_state: int = 42
    ) -> None:
        self.n_folds = n_folds
        self.shuffle = shuffle
        self.random_state = random_state

    def validate(
        self, model: Any, X: np.ndarray, y: np.ndarray
    ) -> dict[str, list[float]]:
        """执行交叉验证，返回每折的指标结果。"""
        kf = KFold(
            n_splits=self.n_folds, shuffle=self.shuffle, random_state=self.random_state
        )
        scoring = ["accuracy", "precision_weighted", "recall_weighted", "f1_weighted"]
        results = cross_validate(model, X, y, cv=kf, scoring=scoring)

        return {
            "accuracy": results["test_accuracy"].tolist(),
            "precision": results["test_precision_weighted"].tolist(),
            "recall": results["test_recall_weighted"].tolist(),
            "f1": results["test_f1_weighted"].tolist(),
        }
