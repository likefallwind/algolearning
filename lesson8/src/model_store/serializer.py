"""模型序列化模块。"""

from __future__ import annotations

from pathlib import Path
from typing import Any


class ModelSerializer:
    """模型序列化器。支持多种格式保存和加载模型。

    支持格式: "joblib", "onnx"
    """

    def save(self, model: Any, path: str | Path, fmt: str = "joblib") -> None:
        """保存模型。

        Args:
            model: 模型对象
            path: 保存路径
            fmt: 格式 ("joblib" 或 "onnx")
        """
        # TODO: 实现多格式保存
        raise NotImplementedError

    def load(self, path: str | Path, fmt: str = "joblib") -> Any:
        """加载模型。

        Args:
            path: 模型路径
            fmt: 格式

        Returns:
            模型对象
        """
        # TODO: 实现多格式加载
        raise NotImplementedError
