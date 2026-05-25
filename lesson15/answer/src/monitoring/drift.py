from __future__ import annotations

import math

import numpy as np

from monitoring.metrics import DRIFT_SCORE


def _ks_statistic(reference: np.ndarray, current: np.ndarray) -> tuple[float, float]:
    values = np.sort(np.concatenate([reference, current]))
    ref_cdf = np.searchsorted(np.sort(reference), values, side="right") / len(reference)
    cur_cdf = np.searchsorted(np.sort(current), values, side="right") / len(current)
    statistic = float(np.max(np.abs(ref_cdf - cur_cdf)))
    effective_n = len(reference) * len(current) / (len(reference) + len(current))
    p_value = min(1.0, 2.0 * math.exp(-2.0 * effective_n * statistic * statistic))
    return statistic, p_value


class DriftDetector:
    def __init__(
        self,
        reference_data: np.ndarray,
        threshold: float = 0.05,
        feature_names: list[str] | None = None,
        trigger_interval: int = 100,
    ) -> None:
        self.reference_data = np.asarray(reference_data)
        self.threshold = threshold
        self.feature_names = feature_names or [f"f{i}" for i in range(self.reference_data.shape[1])]
        self.trigger_interval = trigger_interval
        self._seen = 0
        self._buffer: list[np.ndarray] = []

    def detect(self, current_data: np.ndarray) -> dict[str, object]:
        current = np.asarray(current_data)
        stats: list[float] = []
        p_values: list[float] = []
        for i, name in enumerate(self.feature_names):
            statistic, p_value = _ks_statistic(self.reference_data[:, i], current[:, i])
            stats.append(statistic)
            p_values.append(p_value)
            DRIFT_SCORE.labels(feature_name=name).set(statistic)
        return {
            "is_drifted": any(p < self.threshold for p in p_values),
            "ks_statistics": stats,
            "p_values": p_values,
        }

    def on_prediction(self, sample: np.ndarray) -> None:
        self._seen += 1
        self._buffer.append(np.asarray(sample).reshape(1, -1))
        if self._seen % self.trigger_interval == 0:
            data = np.vstack(self._buffer[-self.trigger_interval :])
            self.detect(data)

