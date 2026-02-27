"""特征管道构建模块。"""

from __future__ import annotations

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from feature_engineering.transformers import OutlierClipper


def create_feature_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
) -> ColumnTransformer:
    """创建特征处理管道。

    数值特征: OutlierClipper → StandardScaler
    类别特征: OneHotEncoder
    """
    transformers: list[tuple[str, Pipeline | OneHotEncoder, list[str]]] = []

    if numeric_features:
        numeric_transformer = Pipeline([
            ("clipper", OutlierClipper()),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("num", numeric_transformer, numeric_features))

    if categorical_features:
        categorical_transformer = OneHotEncoder(handle_unknown="ignore")
        transformers.append(("cat", categorical_transformer, categorical_features))

    return ColumnTransformer(transformers)


def create_full_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
    model_type: str = "logistic_regression",
) -> Pipeline:
    """创建包含预处理和模型的完整管道。"""
    preprocessor = create_feature_pipeline(numeric_features, categorical_features)

    models = {
        "logistic_regression": LogisticRegression(max_iter=1000),
        "random_forest": RandomForestClassifier(n_estimators=100),
    }

    if model_type not in models:
        msg = f"不支持的模型类型: {model_type}"
        raise ValueError(msg)

    return Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", models[model_type]),
    ])
