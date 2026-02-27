"""自定义 Transformer 模块。"""

from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin

class OutlierClipper(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    """异常值裁剪器。将超出指定百分位数范围的值裁剪到边界值。"""

    def __init__(
        self, lower_percentile: float = 1.0, upper_percentile: float = 99.0
    ) -> None:
        self.lower_percentile = lower_percentile
        self.upper_percentile = upper_percentile

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> OutlierClipper:
        """计算每列的上下界百分位数。"""
        self.lower_bound_ = np.percentile(
            X, self.lower_percentile, axis=0, method="lower"
        )
        self.upper_bound_ = np.percentile(
            X, self.upper_percentile, axis=0, method="lower"
        )
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        """将 X 裁剪到 [lower_bound_, upper_bound_]。"""
        return np.clip(X, self.lower_bound_, self.upper_bound_)

class LogTransformer(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    """对数变换器。对特征做 log1p(x) = ln(1+x) 变换。"""

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> LogTransformer:
        """无状态变换，fit 只需返回 self。"""
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        """返回 np.log1p(X)。"""
        return np.log1p(X)

class FeatureSelector(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    """基于方差的特征选择器。
    
    fit 时学习每列方差，transform 时过滤低于阈值的列。
    """

    def __init__(self, threshold: float = 0.01) -> None:
        self.threshold = threshold

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> FeatureSelector:
        """计算每列方差。"""
        self.variances_ = np.var(X, axis=0)
        self.mask_ = self.variances_ > self.threshold
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        """过滤低方差列。"""
        return X[:, self.mask_]
