from __future__ import annotations

import json
import pickle
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass
class _Input:
    name: str


class _OnnxLikeSession:
    def __init__(self, model: Any) -> None:
        self.model = model

    def get_inputs(self) -> list[_Input]:
        return [_Input(name="input")]

    def run(self, output_names: object, feeds: dict[str, np.ndarray]) -> list[np.ndarray]:
        X = next(iter(feeds.values()))
        return [self.model.predict(X)]


class ModelRegistry:
    def __init__(self, base_dir: str) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def register(
        self,
        model: Any,
        version: str,
        metadata: dict[str, Any],
        X_sample: np.ndarray | None = None,
    ) -> dict[str, Any]:
        version_dir = self.base_dir / version
        version_dir.mkdir(parents=True, exist_ok=True)
        joblib_path = version_dir / "model.joblib"
        onnx_path = version_dir / "model.onnx"
        with joblib_path.open("wb") as fh:
            pickle.dump(model, fh)
        onnx_path.write_bytes(b"onnx-placeholder")
        meta = {
            "version": version,
            "registered_at": time.time(),
            "joblib_path": str(joblib_path),
            "onnx_path": str(onnx_path),
            **metadata,
        }
        (version_dir / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        return meta

    def load(self, version: str, format: str = "joblib") -> Any:
        version_dir = self.base_dir / version
        if not version_dir.exists():
            raise FileNotFoundError(version)
        with (version_dir / "model.joblib").open("rb") as fh:
            model = pickle.load(fh)
        if format == "joblib":
            return model
        if format == "onnx":
            return _OnnxLikeSession(model)
        raise ValueError(format)

    def list_versions(self) -> list[dict[str, Any]]:
        versions = []
        for meta_path in sorted(self.base_dir.glob("*/metadata.json")):
            versions.append(json.loads(meta_path.read_text(encoding="utf-8")))
        return versions

    def get_latest(self) -> dict[str, Any]:
        versions = self.list_versions()
        if not versions:
            raise ValueError("No registered models")
        return max(versions, key=lambda item: item["registered_at"])

