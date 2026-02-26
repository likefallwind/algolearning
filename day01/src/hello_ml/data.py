"""数据加载与预处理模块。"""

from typing import Any

import numpy as np


def load_dataset(name: str) -> dict[str, Any]:
    """加载内置数据集。

    支持的数据集: "iris", "wine", "digits"

    返回包含以下 key 的字典:
    - "data": numpy array, 特征矩阵
    - "target": numpy array, 标签
    - "feature_names": list[str], 特征名列表
    - "n_samples": int, 样本数量
    - "n_features": int, 特征数量

    如果 name 不在支持列表中，抛出 ValueError。

    Args:
        name: 数据集名称

    Returns:
        包含数据集信息的字典
    """
    # TODO: 实现此函数
    raise NotImplementedError("请实现 load_dataset 函数")


def split_dataset(
    data: np.ndarray,
    target: np.ndarray,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """将数据集分割为训练集和测试集。

    Args:
        data: 特征矩阵
        target: 标签数组
        test_size: 测试集比例，必须在 (0, 1) 范围内
        random_state: 随机种子

    Returns:
        (X_train, X_test, y_train, y_test)

    Raises:
        ValueError: 如果 test_size 不在 (0, 1) 范围内
    """
    # TODO: 实现此函数
    raise NotImplementedError("请实现 split_dataset 函数")


def get_dataset_summary(dataset: dict[str, Any]) -> str:
    """生成数据集摘要信息的字符串。

    格式: "Dataset: {n_samples} samples, {n_features} features, {n_classes} classes"

    Args:
        dataset: load_dataset 返回的字典

    Returns:
        摘要字符串
    """
    # TODO: 实现此函数
    raise NotImplementedError("请实现 get_dataset_summary 函数")
