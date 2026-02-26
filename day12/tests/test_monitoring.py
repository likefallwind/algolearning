"""Day 12 测试 - 监控与漂移检测。"""

import numpy as np
import pytest

from monitoring.drift import DriftDetector


class TestDriftDetector:
    def test_no_drift_same_distribution(self) -> None:
        """相同分布不应检测到漂移。"""
        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 3))
        current = np.random.normal(0, 1, (1000, 3))
        detector = DriftDetector(reference, threshold=0.05)
        result = detector.detect_ks(current)
        assert not result["is_drifted"]

    def test_drift_different_distribution(self) -> None:
        """不同分布应检测到漂移。"""
        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 3))
        current = np.random.normal(5, 2, (1000, 3))  # 均值和方差都变了
        detector = DriftDetector(reference, threshold=0.05)
        result = detector.detect_ks(current)
        assert result["is_drifted"]

    def test_psi_no_drift(self) -> None:
        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 2))
        current = np.random.normal(0, 1, (1000, 2))
        detector = DriftDetector(reference)
        result = detector.calculate_psi(current)
        assert not result["is_drifted"]

    def test_psi_significant_drift(self) -> None:
        np.random.seed(42)
        reference = np.random.normal(0, 1, (1000, 2))
        current = np.random.normal(5, 1, (1000, 2))
        detector = DriftDetector(reference)
        result = detector.calculate_psi(current)
        assert result["is_drifted"]
        assert all(v > 0.25 for v in result["psi_values"])
