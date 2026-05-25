from __future__ import annotations

import pickle
from pathlib import Path
from typing import Any


class EarlyStopping:
    def __init__(self, monitor: str = "f1_macro", patience: int = 3) -> None:
        self.monitor = monitor
        self.patience = patience
        self.best_score_: float | None = None
        self.bad_epochs_ = 0
        self.trainer: Any | None = None

    def on_epoch_end(self, epoch: int, train_loss: float, val_metrics: dict[str, float]) -> None:
        score = val_metrics[self.monitor]
        if self.best_score_ is None or score > self.best_score_:
            self.best_score_ = score
            self.bad_epochs_ = 0
            return
        self.bad_epochs_ += 1
        if self.bad_epochs_ >= self.patience and self.trainer is not None:
            self.trainer._should_stop = True


class ModelCheckpoint:
    def __init__(self, monitor: str, save_dir: str, model_ref: Any) -> None:
        self.monitor = monitor
        self.save_dir = Path(save_dir)
        self.model_ref = model_ref
        self.best_score_: float | None = None
        self.trainer: Any | None = None
        self.save_dir.mkdir(parents=True, exist_ok=True)

    def on_epoch_end(self, epoch: int, train_loss: float, val_metrics: dict[str, float]) -> None:
        score = val_metrics[self.monitor]
        if self.best_score_ is not None and score <= self.best_score_:
            return
        self.best_score_ = score
        path = self.save_dir / f"checkpoint_epoch{epoch}_f1{score:.4f}.joblib"
        with path.open("wb") as fh:
            pickle.dump(self.model_ref, fh)


class Trainer:
    def __init__(self, model: Any, callbacks: list[Any] | None = None) -> None:
        self.model = model
        self.callbacks = callbacks or []
        self._should_stop = False
        for callback in self.callbacks:
            callback.trainer = self

