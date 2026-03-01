"""Day 12 测试 - 监控与漂移检测。

测试 DriftDetector 的两种检测方法（KS 检验和 PSI）。
使用 numpy 生成正态分布数据，通过改变均值和方差来模拟数据漂移场景。
固定 random_state=42 确保测试可复现。
"""

import numpy as np
import pytest

from monitoring.drift import DriftDetector


class TestDriftDetector:
    """测试数据漂移检测器的 KS 检验和 PSI 功能。"""

    def test_no_drift_same_distribution(self) -> None:
        """两组均来自 N(0,1) 的数据，KS 检验不应判定为漂移。
        同分布下 p-value 通常较大（远超 0.05 阈值）。"""
        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 3))
        current = np.random.normal(0, 1, (1000, 3))
        detector = DriftDetector(reference, threshold=0.05)
        result = detector.detect_ks(current)
        assert not result["is_drifted"]

    def test_drift_different_distribution(self) -> None:
        """基准数据 N(0,1) vs 当前数据 N(5,2)，均值和方差都变了，
        KS 检验应明确检测到漂移。"""
        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 3))
        current = np.random.normal(5, 2, (1000, 3))  # 均值和方差都变了
        detector = DriftDetector(reference, threshold=0.05)
        result = detector.detect_ks(current)
        assert result["is_drifted"]

    def test_psi_no_drift(self) -> None:
        """同分布数据的 PSI 值应很小（< 0.25），不应判定为漂移。"""
        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 2))
        current = np.random.normal(0, 1, (1000, 2))
        detector = DriftDetector(reference)
        result = detector.calculate_psi(current)
        assert not result["is_drifted"]

    def test_psi_significant_drift(self) -> None:
        """均值差 5 个标准差的两组数据，PSI 应远超 0.25 阈值，判定为显著漂移。"""
        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 2))
        current = np.random.normal(5, 1, (1000, 2))
        detector = DriftDetector(reference)
        result = detector.calculate_psi(current)
        assert result["is_drifted"]
        assert all(v > 0.25 for v in result["psi_values"])
