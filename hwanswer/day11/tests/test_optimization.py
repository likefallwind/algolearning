"""Day 11 测试 - 性能优化。

测试 PredictionCache 的核心功能：缓存预测结果、命中统计、未命中统计。
使用 Iris 数据集训练的 RandomForestClassifier 作为底层模型，
验证缓存对相同/不同输入的行为是否正确。
"""

import numpy as np
import pytest
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier

from optimization.cache import PredictionCache


class TestPredictionCache:
    """测试预测缓存的正确性和统计功能。"""

    def setup_method(self) -> None:
        """每个测试前：训练一个固定种子的模型，确保结果可复现。"""
        X, y = load_iris(return_X_y=True)
        self.model = RandomForestClassifier(n_estimators=10, random_state=42).fit(X, y)

    def test_cache_returns_correct_prediction(self) -> None:
        """缓存预测的结果应与直接调用模型预测的结果一致。"""
        cache = PredictionCache(self.model, maxsize=100)
        features = [5.1, 3.5, 1.4, 0.2]
        pred = cache.predict(features)
        expected = int(self.model.predict([features])[0])
        assert pred == expected

    def test_cache_hit(self) -> None:
        """对同一输入预测两次，第二次应命中缓存（hits >= 1）。"""
        cache = PredictionCache(self.model, maxsize=100)
        features = [5.1, 3.5, 1.4, 0.2]
        cache.predict(features)
        cache.predict(features)  # 第二次应该命中缓存
        stats = cache.stats
        assert stats["hits"] >= 1

    def test_cache_miss(self) -> None:
        """对两个不同输入分别预测，两次都应未命中（misses >= 2）。"""
        cache = PredictionCache(self.model, maxsize=100)
        cache.predict([5.1, 3.5, 1.4, 0.2])
        cache.predict([6.2, 2.9, 4.3, 1.3])  # 不同输入，应该不命中
        stats = cache.stats
        assert stats["misses"] >= 2

    def test_cache_stats(self) -> None:
        """stats 属性应返回包含 hits、misses、size 三个键的字典。"""
        cache = PredictionCache(self.model, maxsize=100)
        stats = cache.stats
        assert "hits" in stats
        assert "misses" in stats
        assert "size" in stats
