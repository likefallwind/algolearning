"""实验配置管理模块。"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class ModelConfig:
    """模型配置。"""

    model_type: str = "random_forest"
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class DataConfig:
    """数据配置。"""

    dataset_name: str = "iris"
    test_size: float = 0.2
    random_state: int = 42


@dataclass
class TrainingConfig:
    """训练配置。"""

    seed: int = 42
    cv_folds: int = 5


@dataclass
class ExperimentConfig:
    """完整实验配置。"""

    model: ModelConfig = field(default_factory=ModelConfig)
    data: DataConfig = field(default_factory=DataConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> ExperimentConfig:
        """从 YAML 文件加载配置。"""
        with open(path) as f:
            data = yaml.safe_load(f)

        model_cfg = ModelConfig(**data.get("model", {}))
        data_cfg = DataConfig(**data.get("data", {}))
        training_cfg = TrainingConfig(**data.get("training", {}))

        return cls(model=model_cfg, data=data_cfg, training=training_cfg)

    def to_dict(self) -> dict[str, Any]:
        """将配置转为扁平字典。"""
        return {
            "model.model_type": self.model.model_type,
            "model.params": str(self.model.params),
            "data.dataset_name": self.data.dataset_name,
            "data.test_size": self.data.test_size,
            "data.random_state": self.data.random_state,
            "training.seed": self.training.seed,
            "training.cv_folds": self.training.cv_folds,
        }
