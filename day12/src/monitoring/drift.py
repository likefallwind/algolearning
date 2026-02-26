"""数据漂移检测模块。"""

from __future__ import annotations

import numpy as np


class DriftDetector:
    """数据漂移检测器。

    使用 KS 检验（Kolmogorov-Smirnov）和 PSI（Population Stability Index）
    检测输入数据分布是否发生变化。

    Args:
        reference_data: 基准数据（通常是训练数据）
        threshold: p-value 阈值，低于此值判定为漂移
    """

    def __init__(
        self, reference_data: np.ndarray, threshold: float = 0.05
    ) -> None:
        # TODO: 存储基准数据和阈值
        raise NotImplementedError("请实现 DriftDetector.__init__")

    def detect_ks(self, current_data: np.ndarray) -> dict[str, object]:
        """使用 KS 检验检测漂移。

        对每个特征独立做 KS 检验。

        Args:
            current_data: 当前数据

        Returns:
            {
                "is_drifted": bool,
                "feature_results": [{"feature_idx": int, "statistic": float, "p_value": float, "drifted": bool}, ...]
            }
        """
        # TODO: 使用 scipy.stats.ks_2samp 检测每个特征
        raise NotImplementedError("请实现 DriftDetector.detect_ks")

    def calculate_psi(
        self, current_data: np.ndarray, n_bins: int = 10
    ) -> dict[str, object]:
        """计算 PSI（Population Stability Index）。

        PSI < 0.1: 无显著变化
        0.1 <= PSI < 0.25: 中等变化
        PSI >= 0.25: 显著变化

        Args:
            current_data: 当前数据
            n_bins: 分箱数量

        Returns:
            {"psi_values": list[float], "is_drifted": bool}
        """
        # TODO: 实现 PSI 计算
        raise NotImplementedError("请实现 DriftDetector.calculate_psi")
