from __future__ import annotations

import hashlib
import math
import random
from collections import defaultdict
from typing import Any


class ABRouter:
    def __init__(
        self,
        models: dict[str, Any],
        weights: dict[str, float],
        experiment_salt: str = "credit-risk",
    ) -> None:
        self.models = models
        self.weights = weights
        self.experiment_salt = experiment_salt

    def update_weights(self, weights: dict[str, float]) -> None:
        self.weights = weights

    def route(self, user_id: str | None = None) -> tuple[str, Any]:
        if user_id is None:
            r = random.random()
        else:
            digest = hashlib.sha256(f"{self.experiment_salt}:{user_id}".encode()).hexdigest()
            r = int(digest[:12], 16) / float(0xFFFFFFFFFFFF)
        cumulative = 0.0
        last_name = next(iter(self.weights))
        for name, weight in self.weights.items():
            cumulative += weight
            last_name = name
            if r <= cumulative:
                return name, self.models[name]
        return last_name, self.models[last_name]


class ExperimentAnalyzer:
    def __init__(self) -> None:
        self.results: dict[str, list[bool]] = defaultdict(list)

    def collect(self, model_version: str, outcome: bool) -> None:
        self.results[model_version].append(outcome)

    def is_significant(
        self,
        control: str,
        treatment: str,
        alpha: float = 0.05,
    ) -> dict[str, float | bool]:
        c = self.results.get(control, [])
        t = self.results.get(treatment, [])
        if len(c) < 2 or len(t) < 2:
            return {"is_significant": False, "p_value": 1.0}
        p1 = sum(c) / len(c)
        p2 = sum(t) / len(t)
        pooled = (sum(c) + sum(t)) / (len(c) + len(t))
        se = math.sqrt(max(pooled * (1 - pooled) * (1 / len(c) + 1 / len(t)), 1e-12))
        z = abs(p2 - p1) / se
        p_value = math.erfc(z / math.sqrt(2))
        return {"is_significant": p_value < alpha, "p_value": p_value}

    def get_report(self) -> dict[str, Any]:
        report: dict[str, Any] = {}
        for version, outcomes in self.results.items():
            total = len(outcomes)
            report[version] = {
                "total": total,
                "success_rate": (sum(outcomes) / total) if total else 0.0,
            }
        versions = list(self.results)
        if len(versions) >= 2:
            report["p_value"] = self.is_significant(versions[0], versions[1])["p_value"]
        else:
            report["p_value"] = 1.0
        return report

