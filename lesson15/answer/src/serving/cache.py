from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable


class CachedPredictor:
    def __init__(self, predict_fn: Callable[[tuple], str], maxsize: int = 128) -> None:
        self.predict_fn = predict_fn
        self.maxsize = maxsize
        self._cache: OrderedDict[tuple, str] = OrderedDict()

    def predict(self, features: tuple) -> str:
        if features in self._cache:
            self._cache.move_to_end(features)
            return self._cache[features]
        result = self.predict_fn(features)
        self._cache[features] = result
        if len(self._cache) > self.maxsize:
            self._cache.popitem(last=False)
        return result

