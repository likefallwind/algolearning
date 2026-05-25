"""Day 08 测试 - 模型序列化。

测试 ModelSerializer 的保存/加载功能和 ModelRegistry 的版本管理功能。
使用 Iris 数据集训练一个简单的 RandomForestClassifier 作为测试模型，
通过 tmp_path fixture 在临时目录进行文件操作。
"""

import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import load_iris

from model_store.serializer import ModelSerializer
from model_store.registry import ModelRegistry


class TestSerializer:
    """测试模型序列化器的保存和加载功能。"""

    def test_save_load_joblib(self, tmp_path: object) -> None:
        """序列化后再加载的模型，对相同输入的预测结果应与原模型完全一致。
        验证 joblib 格式的保存/加载不会丢失模型状态。"""
        X, y = load_iris(return_X_y=True)
        model = RandomForestClassifier(n_estimators=10).fit(X, y)
        serializer = ModelSerializer()
        path = f"{tmp_path}/model.joblib"
        serializer.save(model, path, fmt="joblib")
        loaded = serializer.load(path, fmt="joblib")
        # 对比原模型和加载后模型的预测结果
        preds_orig = model.predict(X[:5])
        preds_loaded = loaded.predict(X[:5])
        np.testing.assert_array_equal(preds_orig, preds_loaded)


class TestRegistry:
    """测试模型注册表的版本管理功能。"""

    def test_register_and_load(self, tmp_path: object) -> None:
        """注册模型版本后，应能通过版本号加载出可用的模型对象。"""
        X, y = load_iris(return_X_y=True)
        model = RandomForestClassifier(n_estimators=10).fit(X, y)
        registry = ModelRegistry(f"{tmp_path}/registry")
        version = registry.register(model, "1.0.0", metrics={"accuracy": 0.95})
        assert version.version == "1.0.0"
        loaded = registry.load("1.0.0")
        assert loaded is not None

    def test_list_versions(self, tmp_path: object) -> None:
        """注册两个版本后，list_versions 应返回包含两个版本的列表。"""
        X, y = load_iris(return_X_y=True)
        model = RandomForestClassifier(n_estimators=10).fit(X, y)
        registry = ModelRegistry(f"{tmp_path}/registry")
        registry.register(model, "1.0.0")
        registry.register(model, "1.1.0")
        versions = registry.list_versions()
        assert len(versions) == 2

    def test_get_latest(self, tmp_path: object) -> None:
        """注册 1.0.0 和 2.0.0 后，get_latest 应返回最后注册的 2.0.0 版本。"""
        X, y = load_iris(return_X_y=True)
        model = RandomForestClassifier(n_estimators=10).fit(X, y)
        registry = ModelRegistry(f"{tmp_path}/registry")
        registry.register(model, "1.0.0")
        registry.register(model, "2.0.0")
        latest = registry.get_latest()
        assert latest.version == "2.0.0"
