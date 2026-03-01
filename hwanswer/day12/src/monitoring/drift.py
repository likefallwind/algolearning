"""数据漂移检测模块。"""

from __future__ import annotations

import logging

import numpy as np
from scipy.stats import ks_2samp

logger = logging.getLogger(__name__)


class DriftDetector:
    """数据漂移检测器，支持 KS 检验和 PSI。"""

    def __init__(
        self, reference_data: np.ndarray, threshold: float = 0.05
    ) -> None:
        self.reference_data = reference_data
        self.threshold = threshold

    def detect_ks(self, current_data: np.ndarray) -> dict[str, object]:
        """KS 检验检测每个特征的分布变化（含 Bonferroni 校正）。"""
        feature_results: list[dict[str, object]] = []
        any_drifted = False
        n_features = self.reference_data.shape[1]
        # Bonferroni 校正：多重检验时降低单个阈值
        corrected_threshold = self.threshold / n_features

        for i in range(n_features):
            stat, p_value = ks_2samp(
                self.reference_data[:, i], current_data[:, i]
            )
            drifted = bool(p_value < corrected_threshold)
            any_drifted = any_drifted or drifted
            feature_results.append({
                "feature_idx": i,
                "statistic": float(stat),
                "p_value": float(p_value),
                "drifted": drifted,
            })

        return {"is_drifted": any_drifted, "feature_results": feature_results}

    def calculate_psi(
        self, current_data: np.ndarray, n_bins: int = 10
    ) -> dict[str, object]:
        """PSI 检验计算每个特征的 Population Stability Index。"""
        psi_values: list[float] = []
        eps = 1e-6

        for i in range(self.reference_data.shape[1]):
            ref = self.reference_data[:, i]
            cur = current_data[:, i]

            # 用参考数据的分位数定义桶边界
            breakpoints = np.percentile(
                ref, np.linspace(0, 100, n_bins + 1)
            )
            breakpoints[0] = -np.inf
            breakpoints[-1] = np.inf
            # 去重
            breakpoints = np.unique(breakpoints)

            ref_counts = np.histogram(ref, bins=breakpoints)[0]
            cur_counts = np.histogram(cur, bins=breakpoints)[0]

            ref_pct = ref_counts / len(ref) + eps
            cur_pct = cur_counts / len(cur) + eps

            psi = float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))
            psi_values.append(psi)

        is_drifted = any(v >= 0.25 for v in psi_values)
        return {"psi_values": psi_values, "is_drifted": is_drifted}
