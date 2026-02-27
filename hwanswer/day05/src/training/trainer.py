"""训练器模块。"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
from sklearn.metrics import accuracy_score

from training.callbacks import Callback

logger = logging.getLogger(__name__)


class Trainer:
    """模型训练器，支持回调系统。"""

    def __init__(self, model: Any, callbacks: list[Callback] | None = None) -> None:
        self.model = model
        self.callbacks = callbacks or []
        self._should_stop = False

        # 将 model 注入到所有 checkpoint 回调
        for cb in self.callbacks:
            if hasattr(cb, "model"):
                cb.model = self.model

    def fit(
        self,
        x_train: np.ndarray,
        y_train: np.ndarray,
        x_val: np.ndarray | None = None,
        y_val: np.ndarray | None = None,
        epochs: int = 1,
    ) -> dict[str, list[float]]:
        """训练模型。返回训练历史。"""
        history: dict[str, list[float]] = {"loss": [], "accuracy": []}

        for epoch in range(epochs):
            # 通知回调
            for cb in self.callbacks:
                cb.on_epoch_begin(epoch)

            # 训练
            self.model.fit(x_train, y_train)

            # 计算指标
            train_pred = self.model.predict(x_train)
            train_acc = float(accuracy_score(y_train, train_pred))
            loss = 1.0 - train_acc

            metrics: dict[str, float] = {"accuracy": train_acc}

            if x_val is not None and y_val is not None:
                val_pred = self.model.predict(x_val)
                val_acc = float(accuracy_score(y_val, val_pred))
                metrics["val_accuracy"] = val_acc

            history["loss"].append(loss)
            history["accuracy"].append(train_acc)

            logger.info(
                "Epoch %d/%d - loss: %.4f - accuracy: %.4f",
                epoch + 1, epochs, loss, train_acc,
            )

            # 通知回调
            for cb in self.callbacks:
                cb.on_epoch_end(epoch, loss, metrics)
                if hasattr(cb, "should_stop") and cb.should_stop:
                    self._should_stop = True

            if self._should_stop:
                logger.info("训练在 epoch %d 提前终止", epoch + 1)
                break

        return history

    def predict(self, x: np.ndarray) -> np.ndarray:
        """使用训练好的模型进行预测。"""
        result: np.ndarray = self.model.predict(x)
        return result

    def evaluate(
        self, x: np.ndarray, y: np.ndarray
    ) -> dict[str, float]:
        """评估模型。"""
        pred = self.model.predict(x)
        acc = float(accuracy_score(y, pred))
        return {"accuracy": acc}
