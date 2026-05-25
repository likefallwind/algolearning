"""Day 01 测试 - 数据加载模块。"""

import numpy as np
import pytest

from hello_ml.data import get_dataset_summary, load_dataset, split_dataset


class TestLoadDataset:
    """测试 load_dataset 函数。"""

    def test_load_iris(self) -> None:
        """测试加载 iris 数据集。"""
        dataset = load_dataset("iris")
        assert "data" in dataset
        assert "target" in dataset
        assert "feature_names" in dataset
        assert "n_samples" in dataset
        assert "n_features" in dataset
        assert dataset["n_samples"] == 150
        assert dataset["n_features"] == 4

    def test_load_wine(self) -> None:
        """测试加载 wine 数据集。"""
        dataset = load_dataset("wine")
        assert dataset["n_samples"] == 178
        assert dataset["n_features"] == 13

    def test_load_digits(self) -> None:
        """测试加载 digits 数据集。"""
        dataset = load_dataset("digits")
        assert dataset["n_samples"] == 1797
        assert dataset["n_features"] == 64

    def test_data_types(self) -> None:
        """测试返回数据的类型。"""
        dataset = load_dataset("iris")
        assert isinstance(dataset["data"], np.ndarray)
        assert isinstance(dataset["target"], np.ndarray)
        assert isinstance(dataset["feature_names"], list)
        assert isinstance(dataset["n_samples"], int)
        assert isinstance(dataset["n_features"], int)

    def test_invalid_dataset_name(self) -> None:
        """测试不支持的数据集名称。"""
        with pytest.raises(ValueError):
            load_dataset("invalid_dataset")

    def test_data_shape(self) -> None:
        """测试数据形状是否一致。"""
        dataset = load_dataset("iris")
        assert dataset["data"].shape == (dataset["n_samples"], dataset["n_features"])
        assert dataset["target"].shape == (dataset["n_samples"],)


class TestSplitDataset:
    """测试 split_dataset 函数。"""

    def test_split_basic(self) -> None:
        """测试基本分割功能。"""
        dataset = load_dataset("iris")
        X_train, X_test, y_train, y_test = split_dataset(
            dataset["data"], dataset["target"]
        )
        assert len(X_train) + len(X_test) == dataset["n_samples"]
        assert len(y_train) + len(y_test) == dataset["n_samples"]

    def test_split_ratio(self) -> None:
        """测试分割比例。"""
        data = np.random.rand(100, 4)
        target = np.random.randint(0, 3, 100)
        X_train, X_test, _, _ = split_dataset(data, target, test_size=0.3)
        assert len(X_test) == 30
        assert len(X_train) == 70

    def test_split_reproducible(self) -> None:
        """测试分割的可复现性。"""
        dataset = load_dataset("iris")
        split1 = split_dataset(dataset["data"], dataset["target"], random_state=42)
        split2 = split_dataset(dataset["data"], dataset["target"], random_state=42)
        np.testing.assert_array_equal(split1[0], split2[0])

    def test_invalid_test_size(self) -> None:
        """测试无效的 test_size。"""
        data = np.random.rand(100, 4)
        target = np.random.randint(0, 3, 100)
        with pytest.raises(ValueError):
            split_dataset(data, target, test_size=0.0)
        with pytest.raises(ValueError):
            split_dataset(data, target, test_size=1.0)
        with pytest.raises(ValueError):
            split_dataset(data, target, test_size=-0.5)
        with pytest.raises(ValueError):
            split_dataset(data, target, test_size=1.5)


class TestGetDatasetSummary:
    """测试 get_dataset_summary 函数。"""

    def test_summary_format(self) -> None:
        """测试摘要格式。"""
        dataset = load_dataset("iris")
        summary = get_dataset_summary(dataset)
        assert "150" in summary
        assert "4" in summary
        assert "3" in summary

    def test_summary_is_string(self) -> None:
        """测试返回类型。"""
        dataset = load_dataset("iris")
        summary = get_dataset_summary(dataset)
        assert isinstance(summary, str)
