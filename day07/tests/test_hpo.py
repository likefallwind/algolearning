"""Day 07 测试 - 超参优化。"""

import numpy as np
import pytest
from sklearn.datasets import load_iris

from hpo.optimizer import HyperparameterOptimizer
from hpo.search_space import get_search_space


class TestSearchSpace:
    def test_random_forest_space(self) -> None:
        space = get_search_space("random_forest")
        assert "n_estimators" in space
        assert "max_depth" in space

    def test_invalid_model_type(self) -> None:
        with pytest.raises(ValueError):
            get_search_space("invalid_model")


class TestOptimizer:
    def test_optimize_basic(self) -> None:
        X, y = load_iris(return_X_y=True)
        opt = HyperparameterOptimizer(model_type="random_forest", cv_folds=3)
        best = opt.optimize(X, y, n_trials=5)
        assert isinstance(best, dict)
        assert "n_estimators" in best

    def test_save_best_params(self, tmp_path: object) -> None:
        X, y = load_iris(return_X_y=True)
        opt = HyperparameterOptimizer(model_type="random_forest", cv_folds=3)
        opt.optimize(X, y, n_trials=3)
        filepath = f"{tmp_path}/best.yaml"
        opt.save_best_params(filepath)
        import os
        assert os.path.exists(filepath)
