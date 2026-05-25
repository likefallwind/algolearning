"""超参数优化器模块。"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import optuna
import yaml
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import cross_val_score

from hpo.search_space import get_search_space

logger = logging.getLogger(__name__)

optuna.logging.set_verbosity(optuna.logging.WARNING)

_MODEL_FACTORIES: dict[str, type] = {
    "random_forest": RandomForestClassifier,
    "gradient_boosting": GradientBoostingClassifier,
}


class HyperparameterOptimizer:
    """超参数优化器，基于 Optuna。"""

    def __init__(
        self,
        model_type: str = "random_forest",
        cv_folds: int = 5,
        random_state: int = 42,
    ) -> None:
        self.model_type = model_type
        self.cv_folds = cv_folds
        self.random_state = random_state
        self.search_space = get_search_space(model_type)
        self.best_params: dict[str, Any] = {}
        self.study: optuna.Study | None = None

    def _objective(
        self, trial: optuna.Trial, x: np.ndarray, y: np.ndarray
    ) -> float:
        """Optuna 目标函数。"""
        params: dict[str, Any] = {}
        for name, spec in self.search_space.items():
            if spec["type"] == "int":
                params[name] = trial.suggest_int(name, spec["low"], spec["high"])
            elif spec["type"] == "float":
                params[name] = trial.suggest_float(
                    name, spec["low"], spec["high"], log=spec.get("log", False)
                )

        model_cls = _MODEL_FACTORIES[self.model_type]
        model = model_cls(random_state=self.random_state, **params)
        scores = cross_val_score(model, x, y, cv=self.cv_folds, scoring="accuracy")
        return float(scores.mean())

    def optimize(
        self, x: np.ndarray, y: np.ndarray, n_trials: int = 50
    ) -> dict[str, Any]:
        """运行超参搜索。"""
        self.study = optuna.create_study(direction="maximize")
        self.study.optimize(
            lambda trial: self._objective(trial, x, y),
            n_trials=n_trials,
        )
        self.best_params = dict(self.study.best_params)
        logger.info("最佳参数: %s, 最佳分数: %.4f",
                     self.best_params, self.study.best_value)
        return self.best_params

    def save_best_params(self, filepath: str) -> None:
        """将最佳参数保存为 YAML 文件。"""
        from pathlib import Path
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w") as f:
            yaml.dump(self.best_params, f, default_flow_style=False)
