"""模型封装模块。"""

from typing import Any

import numpy as np


class SimpleClassifier:
    """封装 sklearn 分类器的简单包装类。

    使用示例:
        >>> clf = SimpleClassifier("logistic_regression")
        >>> clf.fit(X_train, y_train)
        >>> predictions = clf.predict(X_test)
        >>> accuracy = clf.score(X_test, y_test)
    """

    def __init__(self, model_type: str = "logistic_regression", **kwargs: Any) -> None:
        """初始化分类器。

        支持的 model_type:
        - "logistic_regression": 逻辑回归
        - "random_forest": 随机森林
        - "svm": 支持向量机

        Args:
            model_type: 模型类型
            **kwargs: 传递给底层 sklearn 模型的参数

        Raises:
            ValueError: 如果 model_type 不在支持列表中
        """
        # TODO: 实现此方法
        # 提示: 根据 model_type 创建对应的 sklearn 模型
        # 提示: 需要一个标志位记录模型是否已训练
        raise NotImplementedError("请实现 __init__ 方法")

    def fit(self, X: np.ndarray, y: np.ndarray) -> "SimpleClassifier":
        """训练模型。

        Args:
            X: 特征矩阵
            y: 标签数组

        Returns:
            self，以支持链式调用
        """
        # TODO: 实现此方法
        raise NotImplementedError("请实现 fit 方法")

    def predict(self, X: np.ndarray) -> np.ndarray:
        """使用训练好的模型进行预测。

        Args:
            X: 特征矩阵

        Returns:
            预测结果数组

        Raises:
            RuntimeError: 如果模型尚未训练
        """
        # TODO: 实现此方法
        raise NotImplementedError("请实现 predict 方法")

    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """计算模型准确率。

        Args:
            X: 特征矩阵
            y: 真实标签

        Returns:
            准确率 (0.0 ~ 1.0)

        Raises:
            RuntimeError: 如果模型尚未训练
        """
        # TODO: 实现此方法
        raise NotImplementedError("请实现 score 方法")
