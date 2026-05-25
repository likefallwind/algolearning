"""自定义 Transformer 模块。"""

from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class OutlierClipper(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    """异常值裁剪器。

    将超出指定百分位数范围的值裁剪到边界值。

    参数:
        lower_percentile: 下界百分位数 (默认 1.0)
        upper_percentile: 上界百分位数 (默认 99.0)
    """

    def __init__(
        self, lower_percentile: float = 1.0, upper_percentile: float = 99.0
    ) -> None:
        self.lower_percentile = lower_percentile
        self.upper_percentile = upper_percentile

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> OutlierClipper:
        # TODO: 计算每列的上下界百分位数，存为 lower_bound_ 和 upper_bound_
        raise NotImplementedError("请实现 OutlierClipper.fit")

    def transform(self, X: np.ndarray) -> np.ndarray:
        # TODO: 将 X 裁剪到 [lower_bound_, upper_bound_]
        raise NotImplementedError("请实现 OutlierClipper.transform")


class LogTransformer(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    """对数变换器。

    对特征做 log1p(x) = ln(1+x) 变换，适用于长尾分布的特征。
    """

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> LogTransformer:
        # TODO: 这是无状态变换，fit 只需返回 self
        raise NotImplementedError("请实现 LogTransformer.fit")

    def transform(self, X: np.ndarray) -> np.ndarray:
        # TODO: 返回 np.log1p(X)
        raise NotImplementedError("请实现 LogTransformer.transform")


class FeatureSelector(BaseEstimator, TransformerMixin):  # type: ignore[misc]
    """基于方差的特征选择器。

    过滤掉方差低于阈值的特征。

    参数:
        threshold: 方差阈值 (默认 0.01)
    """

    def __init__(self, threshold: float = 0.01) -> None:
        self.threshold = threshold

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> FeatureSelector:
        # TODO: 计算每列方差，存为 variances_
        # TODO: 记录高方差特征的索引为 selected_features_
        raise NotImplementedError("请实现 FeatureSelector.fit")

    def transform(self, X: np.ndarray) -> np.ndarray:
        # TODO: 返回经过选择后的特征
        raise NotImplementedError("请实现 FeatureSelector.transform")
