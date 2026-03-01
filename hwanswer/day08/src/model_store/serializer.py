"""模型序列化模块。"""

from __future__ import annotations

from pathlib import Path

import joblib


class ModelSerializer:
    """模型序列化器，支持 joblib 格式。"""

    def save(self, model: object, path: str, fmt: str = "joblib") -> None:
        """保存模型到文件。"""
        filepath = Path(path)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        if fmt == "joblib":
            joblib.dump(model, filepath)
        else:
            msg = f"不支持的格式: {fmt}"
            raise ValueError(msg)

    def load(self, path: str, fmt: str = "joblib") -> object:
        """从文件加载模型。"""
        if fmt == "joblib":
            return joblib.load(path)
        msg = f"不支持的格式: {fmt}"
        raise ValueError(msg)
