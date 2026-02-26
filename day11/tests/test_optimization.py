"""Day 11 测试 - 性能优化。"""

import numpy as np
import pytest
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier

from optimization.cache import PredictionCache


class TestPredictionCache:
    def setup_method(self) -> None:
        X, y = load_iris(return_X_y=True)
        self.model = RandomForestClassifier(n_estimators=10, random_state=42).fit(X, y)

    def test_cache_returns_correct_prediction(self) -> None:
        cache = PredictionCache(self.model, maxsize=100)
        features = [5.1, 3.5, 1.4, 0.2]
        pred = cache.predict(features)
        expected = int(self.model.predict([features])[0])
        assert pred == expected

    def test_cache_hit(self) -> None:
        cache = PredictionCache(self.model, maxsize=100)
        features = [5.1, 3.5, 1.4, 0.2]
        cache.predict(features)
        cache.predict(features)  # 第二次应该命中缓存
        stats = cache.stats
        assert stats["hits"] >= 1

    def test_cache_miss(self) -> None:
        cache = PredictionCache(self.model, maxsize=100)
        cache.predict([5.1, 3.5, 1.4, 0.2])
        cache.predict([6.2, 2.9, 4.3, 1.3])  # 不同输入，应该不命中
        stats = cache.stats
        assert stats["misses"] >= 2

    def test_cache_stats(self) -> None:
        cache = PredictionCache(self.model, maxsize=100)
        stats = cache.stats
        assert "hits" in stats
        assert "misses" in stats
        assert "size" in stats
