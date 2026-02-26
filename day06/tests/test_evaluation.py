"""Day 06 测试 - 模型评估。"""

import numpy as np
import pytest

from evaluation.metrics import MetricsCalculator


class TestMetricsCalculator:
    def setup_method(self) -> None:
        self.calc = MetricsCalculator()
        self.y_true = np.array([0, 1, 1, 0, 1, 0, 1, 1])
        self.y_pred = np.array([0, 1, 0, 0, 1, 1, 1, 1])

    def test_accuracy(self) -> None:
        acc = self.calc.accuracy(self.y_true, self.y_pred)
        assert 0.0 <= acc <= 1.0
        # 6/8 correct
        assert abs(acc - 0.75) < 0.01

    def test_precision(self) -> None:
        prec = self.calc.precision(self.y_true, self.y_pred)
        assert 0.0 <= prec <= 1.0

    def test_recall(self) -> None:
        rec = self.calc.recall(self.y_true, self.y_pred)
        assert 0.0 <= rec <= 1.0

    def test_f1(self) -> None:
        f1 = self.calc.f1(self.y_true, self.y_pred)
        assert 0.0 <= f1 <= 1.0

    def test_compute_all(self) -> None:
        results = self.calc.compute_all(self.y_true, self.y_pred)
        assert "accuracy" in results
        assert "precision" in results
        assert "recall" in results
        assert "f1" in results

    def test_perfect_prediction(self) -> None:
        y = np.array([0, 1, 2, 0, 1])
        acc = self.calc.accuracy(y, y)
        assert acc == 1.0
