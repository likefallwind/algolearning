"""模型封装模块。"""

from typing import Any

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC

model_registry: dict[str, type] = {
    "logistic_regression": LogisticRegression,
    "random_forest": RandomForestClassifier,
    "svm": SVC,
}


class SimpleClassifier:
    """封装 sklearn 分类器的简单包装类。"""

    def __init__(self, model_type: str = "logistic_regression", **kwargs: Any) -> None:
        """初始化分类器。

        Raises:
            ValueError: 如果 model_type 不在支持列表中
        """
        if model_type not in model_registry:
            supported_types = ", ".join(sorted(model_registry.keys()))
            msg = f"不支持的模型类型 '{model_type}'，支持的类型: {supported_types}"
            raise ValueError(msg)

        self.model_type = model_type
        self._model = model_registry[model_type](**kwargs)
        self._is_fitted = False

    def fit(self, x: np.ndarray, y: np.ndarray) -> "SimpleClassifier":
        """训练模型。返回 self 以支持链式调用。"""
        self._model.fit(x, y)
        self._is_fitted = True
        return self

    def predict(self, x: np.ndarray) -> np.ndarray:
        """使用训练好的模型进行预测。

        Raises:
            RuntimeError: 如果模型尚未训练
        """
        if not self._is_fitted:
            msg = "模型尚未训练，请先调用 fit() 方法"
            raise RuntimeError(msg)
        result: np.ndarray = self._model.predict(x)
        return result

    def score(self, x: np.ndarray, y: np.ndarray) -> float:
        """计算模型准确率。

        Raises:
            RuntimeError: 如果模型尚未训练
        """
        if not self._is_fitted:
            msg = "模型尚未训练，请先调用 fit() 方法"
            raise RuntimeError(msg)
        result: float = self._model.score(x, y)
        return result
