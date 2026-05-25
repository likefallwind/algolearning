"""Day 03 测试 - 特征工程。"""

import numpy as np
import pandas as pd
import pytest
from sklearn.datasets import load_iris

from feature_engineering.pipeline import create_feature_pipeline, create_full_pipeline
from feature_engineering.transformers import FeatureSelector, LogTransformer, OutlierClipper


class TestOutlierClipper:
    def test_fit_transform(self) -> None:
        X = np.array([[1, 2], [3, 4], [100, 200], [5, 6]])
        clipper = OutlierClipper(lower_percentile=5, upper_percentile=95)
        result = clipper.fit_transform(X)
        assert result.max() < 100
        assert result.min() >= 1

    def test_returns_self(self) -> None:
        X = np.array([[1], [2], [3]])
        clipper = OutlierClipper()
        assert clipper.fit(X) is clipper

    def test_shape_preserved(self) -> None:
        X = np.random.rand(50, 5)
        clipper = OutlierClipper()
        result = clipper.fit_transform(X)
        assert result.shape == X.shape


class TestLogTransformer:
    def test_basic(self) -> None:
        X = np.array([[0, 1], [2, 3]])
        transformer = LogTransformer()
        result = transformer.fit_transform(X)
        np.testing.assert_array_almost_equal(result, np.log1p(X))

    def test_returns_self(self) -> None:
        transformer = LogTransformer()
        assert transformer.fit(np.array([[1]])) is transformer

    def test_shape_preserved(self) -> None:
        X = np.random.rand(20, 3)
        result = LogTransformer().fit_transform(X)
        assert result.shape == X.shape


class TestFeatureSelector:
    def test_filters_low_variance(self) -> None:
        X = np.array([[1, 0.001], [2, 0.001], [3, 0.001], [4, 0.002]])
        selector = FeatureSelector(threshold=0.01)
        result = selector.fit_transform(X)
        assert result.shape[1] < X.shape[1]

    def test_keeps_high_variance(self) -> None:
        X = np.random.rand(100, 5) * 100
        selector = FeatureSelector(threshold=0.01)
        result = selector.fit_transform(X)
        assert result.shape[1] == 5

    def test_returns_self(self) -> None:
        selector = FeatureSelector()
        assert selector.fit(np.random.rand(10, 3)) is selector


class TestFeaturePipeline:
    def test_create_pipeline(self) -> None:
        pipeline = create_feature_pipeline(
            numeric_features=["a", "b"],
            categorical_features=["c"],
        )
        assert pipeline is not None

    def test_full_pipeline_fit_predict(self) -> None:
        iris = load_iris(as_frame=True)
        df = iris.frame
        feature_names = [c for c in df.columns if c != "target"]
        pipeline = create_full_pipeline(
            numeric_features=feature_names,
            categorical_features=[],
        )
        pipeline.fit(df[feature_names], df["target"])
        predictions = pipeline.predict(df[feature_names])
        assert len(predictions) == len(df)
