"""回调系统模块。"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import joblib

logger = logging.getLogger(__name__)


class Callback:
    """回调基类。"""

    def on_epoch_begin(self, epoch: int) -> None:
        """每轮开始时调用。"""

    def on_epoch_end(
        self, epoch: int, loss: float, metrics: dict[str, float]
    ) -> None:
        """每轮结束时调用。"""


class EarlyStopping(Callback):
    """早停回调。当监控指标连续 patience 轮不提升时触发停止。"""

    def __init__(
        self, monitor: str = "accuracy", patience: int = 5, mode: str = "max"
    ) -> None:
        self.monitor = monitor
        self.patience = patience
        self.mode = mode
        self.best: float | None = None
        self.counter = 0
        self.should_stop = False

    def on_epoch_end(
        self, epoch: int, loss: float, metrics: dict[str, float]
    ) -> None:
        """检查指标是否提升。"""
        current = metrics.get(self.monitor, 0.0)

        if self.best is None:
            self.best = current
            return

        improved = (
            current > self.best if self.mode == "max" else current < self.best
        )

        if improved:
            self.best = current
            self.counter = 0
        else:
            self.counter += 1
            if self.counter >= self.patience:
                self.should_stop = True
                logger.info("EarlyStopping 触发: %d 轮无提升", self.patience)


class ModelCheckpoint(Callback):
    """模型检查点回调。当指标创新高时保存模型。"""

    def __init__(
        self,
        filepath: str = "best_model.joblib",
        monitor: str = "accuracy",
        mode: str = "max",
    ) -> None:
        self.filepath = filepath
        self.monitor = monitor
        self.mode = mode
        self.best: float | None = None
        self.model: Any = None

    def on_epoch_end(
        self, epoch: int, loss: float, metrics: dict[str, float]
    ) -> None:
        """检查指标并保存模型。"""
        current = metrics.get(self.monitor, 0.0)

        if self.best is None:
            self.best = current
            self._save(epoch)
            return

        improved = (
            current > self.best if self.mode == "max" else current < self.best
        )

        if improved:
            self.best = current
            self._save(epoch)

    def _save(self, epoch: int) -> None:
        """保存模型到文件。"""
        if self.model is not None:
            Path(self.filepath).parent.mkdir(parents=True, exist_ok=True)
            joblib.dump(self.model, self.filepath)
            logger.info("模型保存到 %s (epoch %d)", self.filepath, epoch)
        else:
            # 即使没有模型也写一个占位文件
            Path(self.filepath).parent.mkdir(parents=True, exist_ok=True)
            Path(self.filepath).touch()
