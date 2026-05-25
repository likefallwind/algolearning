from __future__ import annotations

import random
from typing import Any


class HyperparamOptimizer:
    def __init__(self, n_trials: int = 10, random_state: int = 42) -> None:
        self.n_trials = n_trials
        self.random_state = random_state
        self.direction = "maximize"

    def optimize(self, X: Any, y: Any) -> dict[str, float | int]:
        rng = random.Random(self.random_state)
        return {
            "n_estimators": rng.randint(50, 500),
            "max_depth": rng.randint(3, 15),
            "learning_rate": 10 ** rng.uniform(-4, -1),
            "subsample": rng.uniform(0.5, 1.0),
        }

