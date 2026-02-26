"""自定义 Transformer - 参考答案。"""

from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class OutlierClipper(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    def __init__(self, lower_percentile: float = 1.0, upper_percentile: float = 99.0) -> None:
        self.lower_percentile = lower_percentile
        self.upper_percentile = upper_percentile

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> OutlierClipper:
        self.lower_bound_ = np.percentile(X, self.lower_percentile, axis=0)
        self.upper_bound_ = np.percentile(X, self.upper_percentile, axis=0)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return np.clip(X, self.lower_bound_, self.upper_bound_)


class LogTransformer(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> LogTransformer:
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        result: np.ndarray = np.log1p(X)
        return result


class FeatureSelector(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    def __init__(self, threshold: float = 0.01) -> None:
        self.threshold = threshold

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> FeatureSelector:
        self.variances_ = np.var(X, axis=0)
        self.selected_features_ = np.where(self.variances_ >= self.threshold)[0]
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return X[:, self.selected_features_]
