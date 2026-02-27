"""Day 04 测试 - 实验管理。"""

import tempfile
from pathlib import Path

import pytest
import yaml

from experiment.config import DataConfig, ExperimentConfig, ModelConfig, TrainingConfig


class TestExperimentConfig:
    def test_default_config(self) -> None:
        config = ExperimentConfig()
        assert config.model.model_type == "random_forest"
        assert config.data.dataset_name == "iris"
        assert config.training.seed == 42

    def test_custom_config(self) -> None:
        config = ExperimentConfig(
            model=ModelConfig(model_type="svm", params={"C": 0.5}),
            data=DataConfig(test_size=0.3),
        )
        assert config.model.model_type == "svm"
        assert config.data.test_size == 0.3

    def test_from_yaml(self) -> None:
        config_data = {
            "model": {"model_type": "random_forest", "params": {"n_estimators": 50}},
            "data": {"dataset_name": "wine", "test_size": 0.25, "random_state": 42},
            "training": {"seed": 123, "cv_folds": 3},
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump(config_data, f)
            f.flush()
            config = ExperimentConfig.from_yaml(f.name)
        assert config.model.model_type == "random_forest"
        assert config.data.dataset_name == "wine"
        assert config.training.seed == 123

    def test_to_dict(self) -> None:
        config = ExperimentConfig()
        d = config.to_dict()
        assert isinstance(d, dict)
        assert "model.model_type" in d or "model_type" in str(d)


class TestExperimentRunner:
    def test_set_seed_reproducibility(self) -> None:
        import numpy as np
        from experiment.runner import ExperimentRunner

        ExperimentRunner.set_seed(42)
        a = np.random.rand(5)
        ExperimentRunner.set_seed(42)
        b = np.random.rand(5)
        assert (a == b).all()
