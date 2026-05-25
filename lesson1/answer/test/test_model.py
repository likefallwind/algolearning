"""Day 01 测试 - 模型封装模块。"""

import numpy as np
import pytest

from hello_ml.data import load_dataset, split_dataset
from hello_ml.model import SimpleClassifier


class TestSimpleClassifierInit:
    """测试 SimpleClassifier 初始化。"""

    def test_init_logistic_regression(self) -> None:
        """测试初始化逻辑回归。"""
        clf = SimpleClassifier("logistic_regression")
        assert clf is not None

    def test_init_random_forest(self) -> None:
        """测试初始化随机森林。"""
        clf = SimpleClassifier("random_forest")
        assert clf is not None

    def test_init_svm(self) -> None:
        """测试初始化 SVM。"""
        clf = SimpleClassifier("svm")
        assert clf is not None

    def test_init_default(self) -> None:
        """测试默认模型类型。"""
        clf = SimpleClassifier()
        assert clf is not None

    def test_init_invalid_type(self) -> None:
        """测试不支持的模型类型。"""
        with pytest.raises(ValueError):
            SimpleClassifier("invalid_model")


class TestSimpleClassifierTraining:
    """测试 SimpleClassifier 训练和预测。"""

    def setup_method(self) -> None:
        """每个测试方法前准备数据。"""
        dataset = load_dataset("iris")
        self.X_train, self.X_test, self.y_train, self.y_test = split_dataset(
            dataset["data"], dataset["target"]
        )

    def test_fit_returns_self(self) -> None:
        """测试 fit 返回 self（链式调用）。"""
        clf = SimpleClassifier("logistic_regression")
        result = clf.fit(self.X_train, self.y_train)
        assert result is clf

    def test_predict_shape(self) -> None:
        """测试预测结果的形状。"""
        clf = SimpleClassifier("logistic_regression")
        clf.fit(self.X_train, self.y_train)
        predictions = clf.predict(self.X_test)
        assert predictions.shape == self.y_test.shape

    def test_predict_without_fit(self) -> None:
        """测试未训练时预测应抛出异常。"""
        clf = SimpleClassifier("logistic_regression")
        with pytest.raises(RuntimeError):
            clf.predict(self.X_test)

    def test_score_without_fit(self) -> None:
        """测试未训练时计算分数应抛出异常。"""
        clf = SimpleClassifier("logistic_regression")
        with pytest.raises(RuntimeError):
            clf.score(self.X_test, self.y_test)

    def test_score_range(self) -> None:
        """测试分数范围。"""
        clf = SimpleClassifier("logistic_regression")
        clf.fit(self.X_train, self.y_train)
        score = clf.score(self.X_test, self.y_test)
        assert 0.0 <= score <= 1.0

    def test_score_reasonable(self) -> None:
        """测试 iris 数据集上的分数是否合理。"""
        clf = SimpleClassifier("logistic_regression")
        clf.fit(self.X_train, self.y_train)
        score = clf.score(self.X_test, self.y_test)
        # Iris 数据集上 logistic regression 应该能达到 > 0.8
        assert score > 0.8

    def test_chain_call(self) -> None:
        """测试链式调用。"""
        clf = SimpleClassifier("logistic_regression")
        score = clf.fit(self.X_train, self.y_train).score(self.X_test, self.y_test)
        assert score > 0.0

    def test_predict_values(self) -> None:
        """测试预测值是否是有效的类别。"""
        clf = SimpleClassifier("random_forest")
        clf.fit(self.X_train, self.y_train)
        predictions = clf.predict(self.X_test)
        unique_classes = np.unique(self.y_train)
        for pred in predictions:
            assert pred in unique_classes


class TestSimpleClassifierKwargs:
    """测试 SimpleClassifier 的额外参数传递。"""

    def test_logistic_regression_with_kwargs(self) -> None:
        """测试逻辑回归的额外参数。"""
        clf = SimpleClassifier("logistic_regression", max_iter=200, C=0.5)
        assert clf is not None

    def test_random_forest_with_kwargs(self) -> None:
        """测试随机森林的额外参数。"""
        clf = SimpleClassifier("random_forest", n_estimators=50, max_depth=5)
        assert clf is not None
