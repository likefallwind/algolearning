"""模型封装模块。"""

import json
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
import numpy as np


modelRegistry = {
    "logistic_regression": LogisticRegression,
    "random_forest": RandomForestClassifier,
    "svm": SVC,
}


class SimpleClassifier:
    """封装 sklearn 分类器的简单包装类。

    使用示例:
        >>> clf = SimpleClassifier("logistic_regression")
        >>> clf.fit(X_train, y_train)
        >>> predictions = clf.predict(X_test)
        >>> accuracy = clf.score(X_test, y_test)
    """

    def __init__(self, model_type="logistic_regression", **kwargs):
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
        if model_type not in modelRegistry:
            supportedTypes = ", ".join(sorted(modelRegistry.keys()))
            msg = f"不支持的模型类型 '{model_type}'，支持的类型: {supportedTypes}"
            raise ValueError(msg)

        self.model_type = model_type
        self._model = modelRegistry[model_type](**kwargs)
        self._isFitted = False

    def fit(self, X, y):
        """训练模型。

        Args:
            X: 特征矩阵
            y: 标签数组

        Returns:
            self，以支持链式调用
        """
        self._model.fit(X, y)
        self._isFitted = True
        return self

    def predict(self, X):
        """使用训练好的模型进行预测。

        Args:
            X: 特征矩阵

        Returns:
            预测结果数组

        Raises:
            RuntimeError: 如果模型尚未训练
        """
        if not self._isFitted:
            msg = "模型尚未训练，请先调用 fit() 方法"
            raise RuntimeError(msg)
        result = self._model.predict(X)
        return result

    def score(self, X, y):
        """计算模型准确率。

        Args:
            X: 特征矩阵
            y: 真实标签

        Returns:
            准确率 (0.0 ~ 1.0)

        Raises:
            RuntimeError: 如果模型尚未训练
        """
        if not self._isFitted:
            msg = "模型尚未训练，请先调用 fit() 方法"
            raise RuntimeError(msg)
        result = self._model.score(X, y)
        return result
