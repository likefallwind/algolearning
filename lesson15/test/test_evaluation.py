"""Day 15 大作业 - 测试：模型序列化与版本管理 (Day 08)。

测试范围：
- ModelRegistry.register()：保存 joblib + ONNX 双格式，写入元数据 JSON
- ModelRegistry.load()：分别用 joblib / onnx 格式加载，预测结果一致
- ModelRegistry.list_versions()：返回所有版本信息列表
- ModelRegistry.get_latest()：返回最新注册的版本

验收要点：
- ONNX 模型预测结果与 sklearn 模型预测结果一致（误差 < 1%）
- 元数据 JSON 必须包含规定字段（version / registered_at / accuracy / f1_macro / joblib_path / onnx_path）
- get_latest() 返回时间最新的版本
"""

import json
import os
import tempfile
import time

import numpy as np
import pytest
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from models.registry import ModelRegistry


# ──────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────

@pytest.fixture
def trained_sklearn_pipeline():
    """训练一个简单的 sklearn Pipeline（StandardScaler + LogisticRegression）。"""
    X, y = make_classification(
        n_samples=200, n_features=4, n_classes=3,
        n_informative=3, n_clusters_per_class=1, random_state=42,
    )
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=200, random_state=42)),
    ])
    pipeline.fit(X_train, y_train)
    return pipeline, X_train, X_test, y_train, y_test


@pytest.fixture
def sample_metadata() -> dict:
    """模拟模型注册时的评估元数据。"""
    return {
        "accuracy": 0.850,
        "f1_macro": 0.830,
    }


# ──────────────────────────────────────────────
# ModelRegistry.register() 测试
# ──────────────────────────────────────────────

class TestModelRegistryRegister:
    """测试模型注册功能：双格式保存 + 元数据写入。"""

    def test_register_creates_joblib_file(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """register() 后，版本目录下应存在 .joblib 文件。"""
        pipeline, X_train, _, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v1.0.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            version_dir = os.path.join(registry_dir, "v1.0.0")
            files = os.listdir(version_dir)
            assert any(f.endswith(".joblib") for f in files)

    def test_register_creates_onnx_file(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """register() 后，版本目录下应存在 .onnx 文件。"""
        pipeline, X_train, _, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v1.0.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            version_dir = os.path.join(registry_dir, "v1.0.0")
            files = os.listdir(version_dir)
            assert any(f.endswith(".onnx") for f in files)

    def test_register_writes_metadata_json(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """register() 后，版本目录下应存在 metadata.json 且包含所有必要字段。"""
        pipeline, X_train, _, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v1.0.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            version_dir = os.path.join(registry_dir, "v1.0.0")
            meta_path = os.path.join(version_dir, "metadata.json")
            assert os.path.exists(meta_path)
            with open(meta_path) as f:
                meta = json.load(f)
            required_fields = {
                "version", "registered_at", "accuracy", "f1_macro",
                "joblib_path", "onnx_path",
            }
            assert required_fields.issubset(set(meta.keys()))

    def test_register_metadata_version_matches(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """metadata.json 中的 version 字段应与注册时传入的版本字符串一致。"""
        pipeline, X_train, _, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v2.3.1", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            meta_path = os.path.join(registry_dir, "v2.3.1", "metadata.json")
            meta = json.load(open(meta_path))
            assert meta["version"] == "v2.3.1"


# ──────────────────────────────────────────────
# ModelRegistry.load() 测试
# ──────────────────────────────────────────────

class TestModelRegistryLoad:
    """测试模型加载功能：两种格式均可正确预测。"""

    def test_load_joblib_predicts(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """load(format='joblib') 返回的模型应能对测试集做出预测。"""
        pipeline, X_train, X_test, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v1.0.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            loaded_model = registry.load("v1.0.0", format="joblib")
            preds = loaded_model.predict(X_test)
            assert len(preds) == len(X_test)

    def test_load_onnx_predicts(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """load(format='onnx') 返回的推理会话应能对测试集做出预测。"""
        pipeline, X_train, X_test, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v1.0.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            onnx_session = registry.load("v1.0.0", format="onnx")
            input_name = onnx_session.get_inputs()[0].name
            raw_result = onnx_session.run(None, {input_name: X_test.astype(np.float32)})
            preds = raw_result[0]
            assert len(preds) == len(X_test)

    def test_onnx_and_joblib_predictions_consistent(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """ONNX 模型与 joblib 模型的预测结果一致率应 >= 99%。"""
        pipeline, X_train, X_test, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v1.0.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))

            # joblib 预测
            joblib_model = registry.load("v1.0.0", format="joblib")
            joblib_preds = joblib_model.predict(X_test)

            # ONNX 预测
            onnx_session = registry.load("v1.0.0", format="onnx")
            input_name = onnx_session.get_inputs()[0].name
            onnx_preds = onnx_session.run(None, {input_name: X_test.astype(np.float32)})[0]

            consistency = np.mean(joblib_preds == onnx_preds)
            assert consistency >= 0.99, f"ONNX 与 joblib 预测一致率只有 {consistency:.2%}"

    def test_load_nonexistent_version_raises(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """加载不存在的版本应抛出异常（FileNotFoundError 或 ValueError）。"""
        pipeline, X_train, _, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            with pytest.raises((FileNotFoundError, ValueError, KeyError)):
                registry.load("v99.99.99", format="joblib")


# ──────────────────────────────────────────────
# ModelRegistry.list_versions() / get_latest() 测试
# ──────────────────────────────────────────────

class TestModelRegistryVersionManagement:
    """测试版本列表和最新版本查询。"""

    def test_list_versions_returns_all_registered(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """注册 2 个版本后，list_versions() 应返回包含 2 条记录的列表。"""
        pipeline, X_train, _, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v1.0.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            registry.register(pipeline, version="v1.1.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            versions = registry.list_versions()
            assert len(versions) == 2

    def test_list_versions_empty_when_no_models(self) -> None:
        """空注册表中 list_versions() 应返回空列表。"""
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            assert registry.list_versions() == []

    def test_get_latest_returns_most_recent(
        self, trained_sklearn_pipeline, sample_metadata
    ) -> None:
        """get_latest() 应返回最后注册的版本（按 registered_at 最新）。"""
        pipeline, X_train, _, _, _ = trained_sklearn_pipeline
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            registry.register(pipeline, version="v1.0.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            time.sleep(0.01)  # 确保时间戳不同
            registry.register(pipeline, version="v1.1.0", metadata=sample_metadata,
                              X_sample=X_train[:1].astype(np.float32))
            latest = registry.get_latest()
            assert latest["version"] == "v1.1.0"

    def test_get_latest_raises_when_empty(self) -> None:
        """空注册表中调用 get_latest() 应抛出异常。"""
        with tempfile.TemporaryDirectory() as registry_dir:
            registry = ModelRegistry(base_dir=registry_dir)
            with pytest.raises((ValueError, IndexError)):
                registry.get_latest()
