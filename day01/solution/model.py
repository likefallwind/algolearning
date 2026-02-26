"""模型封装模块 - 参考答案。"""

from typing import Any

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC

_MODEL_REGISTRY: dict[str, type] = {
    "logistic_regression": LogisticRegression,
    "random_forest": RandomForestClassifier,
    "svm": SVC,
}


class SimpleClassifier:
    """封装 sklearn 分类器的简单包装类。"""

    def __init__(self, model_type: str = "logistic_regression", **kwargs: Any) -> None:
        """初始化分类器。

        Args:
            model_type: 模型类型
            **kwargs: 传递给底层 sklearn 模型的参数

        Raises:
            ValueError: 如果 model_type 不在支持列表中
        """
        if model_type not in _MODEL_REGISTRY:
            supported = ", ".join(sorted(_MODEL_REGISTRY.keys()))
            msg = f"不支持的模型类型 '{model_type}'，支持的类型: {supported}"
            raise ValueError(msg)

        self.model_type = model_type
        self._model = _MODEL_REGISTRY[model_type](**kwargs)
        self._is_fitted = False

    def fit(self, X: np.ndarray, y: np.ndarray) -> "SimpleClassifier":  # noqa: N803
        """训练模型。

        Args:
            X: 特征矩阵
            y: 标签数组

        Returns:
            self，以支持链式调用
        """
        self._model.fit(X, y)
        self._is_fitted = True
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:  # noqa: N803
        """使用训练好的模型进行预测。

        Args:
            X: 特征矩阵

        Returns:
            预测结果数组

        Raises:
            RuntimeError: 如果模型尚未训练
        """
        if not self._is_fitted:
            msg = "模型尚未训练，请先调用 fit() 方法"
            raise RuntimeError(msg)
        result: np.ndarray = self._model.predict(X)
        return result

    def score(self, X: np.ndarray, y: np.ndarray) -> float:  # noqa: N803
        """计算模型准确率。

        Args:
            X: 特征矩阵
            y: 真实标签

        Returns:
            准确率

        Raises:
            RuntimeError: 如果模型尚未训练
        """
        if not self._is_fitted:
            msg = "模型尚未训练，请先调用 fit() 方法"
            raise RuntimeError(msg)
        result: float = self._model.score(X, y)
        return result
