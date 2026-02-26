"""Day 08 测试 - 模型序列化。"""

import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import load_iris

from model_store.serializer import ModelSerializer
from model_store.registry import ModelRegistry


class TestSerializer:
    def test_save_load_joblib(self, tmp_path: object) -> None:
        X, y = load_iris(return_X_y=True)
        model = RandomForestClassifier(n_estimators=10).fit(X, y)
        serializer = ModelSerializer()
        path = f"{tmp_path}/model.joblib"
        serializer.save(model, path, fmt="joblib")
        loaded = serializer.load(path, fmt="joblib")
        preds_orig = model.predict(X[:5])
        preds_loaded = loaded.predict(X[:5])
        np.testing.assert_array_equal(preds_orig, preds_loaded)


class TestRegistry:
    def test_register_and_load(self, tmp_path: object) -> None:
        X, y = load_iris(return_X_y=True)
        model = RandomForestClassifier(n_estimators=10).fit(X, y)
        registry = ModelRegistry(f"{tmp_path}/registry")
        version = registry.register(model, "1.0.0", metrics={"accuracy": 0.95})
        assert version.version == "1.0.0"
        loaded = registry.load("1.0.0")
        assert loaded is not None

    def test_list_versions(self, tmp_path: object) -> None:
        X, y = load_iris(return_X_y=True)
        model = RandomForestClassifier(n_estimators=10).fit(X, y)
        registry = ModelRegistry(f"{tmp_path}/registry")
        registry.register(model, "1.0.0")
        registry.register(model, "1.1.0")
        versions = registry.list_versions()
        assert len(versions) == 2

    def test_get_latest(self, tmp_path: object) -> None:
        X, y = load_iris(return_X_y=True)
        model = RandomForestClassifier(n_estimators=10).fit(X, y)
        registry = ModelRegistry(f"{tmp_path}/registry")
        registry.register(model, "1.0.0")
        registry.register(model, "2.0.0")
        latest = registry.get_latest()
        assert latest.version == "2.0.0"
