"""Day 06 测试 - 模型评估。

测试 MetricsCalculator 的各项指标计算功能，使用固定的 y_true 和 y_pred
验证准确率、精确率、召回率、F1 分数的正确性。
"""

import numpy as np
import pytest

from evaluation.metrics import MetricsCalculator


class TestMetricsCalculator:
    """测试多指标评估器的各个计算方法。"""

    def setup_method(self) -> None:
        """每个测试方法前初始化：创建计算器实例并准备固定的测试数据。
        y_true = [0,1,1,0,1,0,1,1]，y_pred = [0,1,0,0,1,1,1,1]
        其中 6/8 预测正确，accuracy 应为 0.75。"""
        self.calc = MetricsCalculator()
        self.y_true = np.array([0, 1, 1, 0, 1, 0, 1, 1])
        self.y_pred = np.array([0, 1, 0, 0, 1, 1, 1, 1])

    def test_accuracy(self) -> None:
        """测试准确率计算：6/8 = 0.75，结果应在 [0, 1] 范围内且约等于 0.75。"""
        acc = self.calc.accuracy(self.y_true, self.y_pred)
        assert 0.0 <= acc <= 1.0
        # 6/8 correct
        assert abs(acc - 0.75) < 0.01

    def test_precision(self) -> None:
        """测试精确率计算：结果应在 [0, 1] 范围内（weighted 模式）。"""
        prec = self.calc.precision(self.y_true, self.y_pred)
        assert 0.0 <= prec <= 1.0

    def test_recall(self) -> None:
        """测试召回率计算：结果应在 [0, 1] 范围内（weighted 模式）。"""
        rec = self.calc.recall(self.y_true, self.y_pred)
        assert 0.0 <= rec <= 1.0

    def test_f1(self) -> None:
        """测试 F1 分数计算：结果应在 [0, 1] 范围内（weighted 模式）。"""
        f1 = self.calc.f1(self.y_true, self.y_pred)
        assert 0.0 <= f1 <= 1.0

    def test_compute_all(self) -> None:
        """测试 compute_all：应返回包含所有四项指标的字典。"""
        results = self.calc.compute_all(self.y_true, self.y_pred)
        assert "accuracy" in results
        assert "precision" in results
        assert "recall" in results
        assert "f1" in results

    def test_perfect_prediction(self) -> None:
        """测试完美预测场景：y_true == y_pred 时 accuracy 应为 1.0。"""
        y = np.array([0, 1, 2, 0, 1])
        acc = self.calc.accuracy(y, y)
        assert acc == 1.0
