"""数据加载与预处理模块 - 参考答案。"""

from typing import Any

import numpy as np
from sklearn.datasets import load_digits, load_iris, load_wine
from sklearn.model_selection import train_test_split

_DATASET_LOADERS = {
    "iris": load_iris,
    "wine": load_wine,
    "digits": load_digits,
}


def load_dataset(name: str) -> dict[str, Any]:
    """加载内置数据集。

    支持的数据集: "iris", "wine", "digits"

    Args:
        name: 数据集名称

    Returns:
        包含数据集信息的字典

    Raises:
        ValueError: 如果 name 不在支持列表中
    """
    if name not in _DATASET_LOADERS:
        supported = ", ".join(sorted(_DATASET_LOADERS.keys()))
        msg = f"不支持的数据集 '{name}'，支持的数据集: {supported}"
        raise ValueError(msg)

    sklearn_dataset = _DATASET_LOADERS[name]()

    return {
        "data": sklearn_dataset.data,
        "target": sklearn_dataset.target,
        "feature_names": list(sklearn_dataset.feature_names),
        "n_samples": int(sklearn_dataset.data.shape[0]),
        "n_features": int(sklearn_dataset.data.shape[1]),
    }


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
        test_size: 测试集比例
        random_state: 随机种子

    Returns:
        (X_train, X_test, y_train, y_test)

    Raises:
        ValueError: 如果 test_size 不在 (0, 1) 范围内
    """
    if not 0 < test_size < 1:
        msg = f"test_size 必须在 (0, 1) 范围内，当前值: {test_size}"
        raise ValueError(msg)

    x_train, x_test, y_train, y_test = train_test_split(
        data, target, test_size=test_size, random_state=random_state
    )
    return x_train, x_test, y_train, y_test


def get_dataset_summary(dataset: dict[str, Any]) -> str:
    """生成数据集摘要信息的字符串。

    Args:
        dataset: load_dataset 返回的字典

    Returns:
        摘要字符串
    """
    n_samples = dataset["n_samples"]
    n_features = dataset["n_features"]
    n_classes = len(np.unique(dataset["target"]))
    return f"Dataset: {n_samples} samples, {n_features} features, {n_classes} classes"
