"""训练器模块。"""

from __future__ import annotations

from typing import Any

import numpy as np

from training.callbacks import Callback


class Trainer:
    """模块化训练器。

    提供训练、评估、预测功能，支持回调机制。

    使用示例:
        trainer = Trainer(model, callbacks=[EarlyStopping(), ModelCheckpoint()])
        history = trainer.fit(X_train, y_train, X_val, y_val, epochs=100)
        predictions = trainer.predict(X_test)
    """

    def __init__(
        self,
        model: Any,
        callbacks: list[Callback] | None = None,
    ) -> None:
        # TODO: 实现初始化
        raise NotImplementedError("请实现 Trainer.__init__")

    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray | None = None,
        y_val: np.ndarray | None = None,
        epochs: int = 10,
    ) -> dict[str, list[float]]:
        """训练模型。

        Args:
            X_train, y_train: 训练数据
            X_val, y_val: 验证数据（可选）
            epochs: 训练轮数

        Returns:
            训练历史，包含每轮的 loss 和 metrics
        """
        # TODO: 实现训练循环 + 回调调用
        raise NotImplementedError("请实现 Trainer.fit")

    def evaluate(self, X: np.ndarray, y: np.ndarray) -> dict[str, float]:
        """评估模型。

        Returns:
            指标字典
        """
        # TODO: 实现评估
        raise NotImplementedError("请实现 Trainer.evaluate")

    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测。"""
        # TODO: 实现预测
        raise NotImplementedError("请实现 Trainer.predict")
