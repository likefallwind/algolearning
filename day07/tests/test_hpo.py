"""Day 07 测试 - 超参优化。

测试搜索空间定义（get_search_space）和超参优化器（HyperparameterOptimizer）。
使用 Iris 数据集，以较少的 n_trials 快速验证优化流程。
"""

import numpy as np
import pytest
from sklearn.datasets import load_iris

from hpo.optimizer import HyperparameterOptimizer
from hpo.search_space import get_search_space


class TestSearchSpace:
    """测试搜索空间定义函数。"""

    def test_random_forest_space(self) -> None:
        """random_forest 搜索空间应包含 n_estimators 和 max_depth 两个关键超参。"""
        space = get_search_space("random_forest")
        assert "n_estimators" in space
        assert "max_depth" in space

    def test_invalid_model_type(self) -> None:
        """不支持的模型类型应抛出 ValueError。"""
        with pytest.raises(ValueError):
            get_search_space("invalid_model")


class TestOptimizer:
    """测试超参优化器的核心功能。"""

    def test_optimize_basic(self) -> None:
        """使用 5 次试验优化 random_forest，应返回包含 n_estimators 的最佳参数字典。"""
        X, y = load_iris(return_X_y=True)
        opt = HyperparameterOptimizer(model_type="random_forest", cv_folds=3)
        best = opt.optimize(X, y, n_trials=5)
        assert isinstance(best, dict)
        assert "n_estimators" in best

    def test_save_best_params(self, tmp_path: object) -> None:
        """优化完成后，save_best_params 应将最佳参数保存为 YAML 文件。"""
        X, y = load_iris(return_X_y=True)
        opt = HyperparameterOptimizer(model_type="random_forest", cv_folds=3)
        opt.optimize(X, y, n_trials=3)
        filepath = f"{tmp_path}/best.yaml"
        opt.save_best_params(filepath)
        import os
        assert os.path.exists(filepath)
