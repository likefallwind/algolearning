"""回调系统模块。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class Callback(ABC):
    """回调基类。定义训练过程中可插入的钩子。"""

    def on_epoch_start(self, epoch: int, logs: dict[str, Any] | None = None) -> None:
        """每轮训练开始时调用。"""

    def on_epoch_end(
        self, epoch: int, train_loss: float, val_metrics: dict[str, float]
    ) -> None:
        """每轮训练结束时调用。"""

    def on_train_end(self, logs: dict[str, Any] | None = None) -> None:
        """训练结束时调用。"""

    @property
    def should_stop(self) -> bool:
        """是否应该停止训练。"""
        return False


class EarlyStopping(Callback):
    """早停回调。

    当监控指标连续 patience 轮不提升时，设置停止标志。

    Args:
        monitor: 监控的指标名（如 "accuracy"）
        patience: 容忍不提升的轮数
        mode: "max"（指标越大越好）或 "min"（指标越小越好）
    """

    def __init__(
        self, monitor: str = "accuracy", patience: int = 5, mode: str = "max"
    ) -> None:
        # TODO: 实现初始化
        raise NotImplementedError("请实现 EarlyStopping.__init__")

    def on_epoch_end(
        self, epoch: int, train_loss: float, val_metrics: dict[str, float]
    ) -> None:
        # TODO: 检查指标是否提升，更新 counter
        raise NotImplementedError("请实现 EarlyStopping.on_epoch_end")

    @property
    def should_stop(self) -> bool:
        # TODO: 返回是否应该停止
        raise NotImplementedError("请实现 EarlyStopping.should_stop")


class ModelCheckpoint(Callback):
    """模型检查点回调。

    在验证指标提升时保存模型。

    Args:
        filepath: 模型保存路径
        monitor: 监控的指标名
        mode: "max" 或 "min"
    """

    def __init__(
        self,
        filepath: str | Path = "best_model.joblib",
        monitor: str = "accuracy",
        mode: str = "max",
    ) -> None:
        # TODO: 实现初始化
        raise NotImplementedError("请实现 ModelCheckpoint.__init__")

    def on_epoch_end(
        self, epoch: int, train_loss: float, val_metrics: dict[str, float]
    ) -> None:
        # TODO: 如果指标提升，保存模型
        raise NotImplementedError("请实现 ModelCheckpoint.on_epoch_end")
