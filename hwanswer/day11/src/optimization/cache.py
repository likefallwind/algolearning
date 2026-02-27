"""预测缓存模块。"""

from __future__ import annotations

import hashlib
from functools import lru_cache
from typing import Any

import numpy as np


class PredictionCache:
    """LRU 缓存封装，缓存模型预测结果。"""

    def __init__(self, model: Any, maxsize: int = 1000) -> None:
        self.model = model
        self.maxsize = maxsize
        self._hits = 0
        self._misses = 0
        self._cache: dict[str, int] = {}

    def _get_cache_key(self, features: list[float]) -> str:
        """计算特征的 MD5 哈希作为缓存键。"""
        feature_str = ",".join(f"{f:.6f}" for f in features)
        return hashlib.md5(feature_str.encode()).hexdigest()  # noqa: S324

    def predict(self, features: list[float]) -> int:
        """带缓存的预测。"""
        key = self._get_cache_key(features)

        if key in self._cache:
            self._hits += 1
            return self._cache[key]

        self._misses += 1
        x = np.array(features).reshape(1, -1)
        prediction = int(self.model.predict(x)[0])

        if len(self._cache) < self.maxsize:
            self._cache[key] = prediction

        return prediction

    @property
    def stats(self) -> dict[str, int]:
        """缓存统计信息。"""
        return {
            "hits": self._hits,
            "misses": self._misses,
            "size": len(self._cache),
        }
