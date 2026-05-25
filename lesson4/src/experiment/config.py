"""实验配置管理模块。"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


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
        """从 YAML 文件加载配置。

        Args:
            path: YAML 文件路径

        Returns:
            实验配置对象
        """
        # TODO: 使用 omegaconf 加载 YAML 并构建 ExperimentConfig
        raise NotImplementedError("请实现 from_yaml")

    def to_dict(self) -> dict[str, Any]:
        """将配置转为扁平字典（用于 MLflow 参数记录）。

        Returns:
            扁平化的参数字典，如 {"model.model_type": "random_forest", ...}
        """
        # TODO: 实现配置扁平化
        raise NotImplementedError("请实现 to_dict")
