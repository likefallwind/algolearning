"""特征管道构建模块。"""

from __future__ import annotations

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline


def create_feature_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
) -> ColumnTransformer:
    """创建特征处理管道。

    数值特征处理流程: OutlierClipper → StandardScaler
    类别特征处理流程: OneHotEncoder

    Args:
        numeric_features: 数值特征列名列表
        categorical_features: 类别特征列名列表

    Returns:
        配置好的 ColumnTransformer
    """
    # TODO: 实现特征管道
    raise NotImplementedError("请实现 create_feature_pipeline")


def create_full_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
    model_type: str = "logistic_regression",
) -> Pipeline:
    """创建包含预处理和模型的完整管道。

    Args:
        numeric_features: 数值特征列名列表
        categorical_features: 类别特征列名列表
        model_type: 模型类型 ("logistic_regression", "random_forest")

    Returns:
        完整的 sklearn Pipeline
    """
    # TODO: 实现完整管道
    raise NotImplementedError("请实现 create_full_pipeline")
