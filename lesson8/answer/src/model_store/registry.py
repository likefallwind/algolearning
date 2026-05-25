"""模型注册表模块。"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import joblib

logger = logging.getLogger(__name__)


@dataclass
class ModelVersion:
    """模型版本信息。"""

    version: str
    registered_at: str = ""
    metrics: dict[str, float] = field(default_factory=dict)
    model_path: str = ""

    def to_dict(self) -> dict[str, Any]:
        """转为字典。"""
        return {
            "version": self.version,
            "registered_at": self.registered_at,
            "metrics": self.metrics,
            "model_path": self.model_path,
        }


class ModelRegistry:
    """模型版本注册表。"""

    def __init__(self, registry_dir: str) -> None:
        self.registry_dir = Path(registry_dir)
        self.registry_dir.mkdir(parents=True, exist_ok=True)
        self._versions: list[ModelVersion] = []
        self._load_registry()

    def _load_registry(self) -> None:
        """加载已有的注册信息。"""
        meta_path = self.registry_dir / "registry.json"
        if meta_path.exists():
            with open(meta_path) as f:
                data = json.load(f)
            self._versions = [
                ModelVersion(**v) for v in data.get("versions", [])
            ]

    def _save_registry(self) -> None:
        """保存注册信息到 JSON。"""
        meta_path = self.registry_dir / "registry.json"
        data = {"versions": [v.to_dict() for v in self._versions]}
        with open(meta_path, "w") as f:
            json.dump(data, f, indent=2)

    def register(
        self,
        model: object,
        version: str,
        metrics: dict[str, float] | None = None,
    ) -> ModelVersion:
        """注册一个模型版本。"""
        version_dir = self.registry_dir / version
        version_dir.mkdir(parents=True, exist_ok=True)

        model_path = str(version_dir / "model.joblib")
        joblib.dump(model, model_path)

        mv = ModelVersion(
            version=version,
            registered_at=datetime.now().isoformat(),
            metrics=metrics or {},
            model_path=model_path,
        )
        self._versions.append(mv)
        self._save_registry()

        logger.info("注册模型版本: %s", version)
        return mv

    def load(self, version: str) -> object:
        """加载指定版本的模型。"""
        for v in self._versions:
            if v.version == version:
                return joblib.load(v.model_path)
        msg = f"版本 {version} 不存在"
        raise ValueError(msg)

    def list_versions(self) -> list[ModelVersion]:
        """列出所有版本。"""
        return list(self._versions)

    def get_latest(self) -> ModelVersion:
        """获取最新版本。"""
        if not self._versions:
            msg = "没有注册的模型版本"
            raise ValueError(msg)
        return self._versions[-1]
