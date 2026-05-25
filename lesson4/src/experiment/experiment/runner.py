"""实验运行器模块。"""

from __future__ import annotations

import random
from typing import Any

import numpy as np
from sklearn.datasets import load_iris, load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.svm import SVC

from experiment.config import ExperimentConfig
from experiment.tracker import ExperimentTracker

_DATASET_LOADERS = {
    "iris": load_iris,
    "wine": load_wine,
}

_MODEL_FACTORIES: dict[str, type] = {
    "random_forest": RandomForestClassifier,
    "logistic_regression": LogisticRegression,
    "svm": SVC,
}


class ExperimentRunner:
    """整合配置+追踪的实验运行器。"""

    def __init__(self, config: ExperimentConfig, tracker: ExperimentTracker) -> None:
        self.config = config
        self.tracker = tracker

    def run(self, run_name: str | None = None) -> dict[str, float]:
        """运行一次完整实验。"""
        self.tracker.start_run(run_name)
        self.tracker.log_params(self.config.to_dict())

        self.set_seed(self.config.training.seed)

        # 加载数据
        loader = _DATASET_LOADERS.get(self.config.data.dataset_name)
        if loader is None:
            msg = f"不支持的数据集: {self.config.data.dataset_name}"
            raise ValueError(msg)

        data = loader()
        x_train, x_test, y_train, y_test = train_test_split(
            data.data,
            data.target,
            test_size=self.config.data.test_size,
            random_state=self.config.data.random_state,
        )

        # 训练模型
        model_cls = _MODEL_FACTORIES.get(self.config.model.model_type)
        if model_cls is None:
            msg = f"不支持的模型类型: {self.config.model.model_type}"
            raise ValueError(msg)

        model = model_cls(**self.config.model.params)
        model.fit(x_train, y_train)

        # 评估
        accuracy = float(model.score(x_test, y_test))
        cv_scores = cross_val_score(
            model, data.data, data.target, cv=self.config.training.cv_folds
        )

        metrics = {
            "accuracy": accuracy,
            "cv_mean": float(cv_scores.mean()),
            "cv_std": float(cv_scores.std()),
        }

        self.tracker.log_metrics(metrics)
        self.tracker.end_run()

        return metrics

    @staticmethod
    def set_seed(seed: int) -> None:
        """设置随机种子以保证可复现性。"""
        random.seed(seed)
        np.random.seed(seed)  # noqa: NPY002
