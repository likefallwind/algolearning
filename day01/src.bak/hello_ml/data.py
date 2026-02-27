"""数据加载与预处理模块。"""

import os
import sys
import numpy as np
from sklearn.datasets import load_iris, load_wine, load_digits
from sklearn.model_selection import train_test_split


datasetLoaders = {
    "iris": load_iris,
    "wine": load_wine,
    "digits": load_digits,
}


def load_dataset(name):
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
    if name not in datasetLoaders:
        supportedNames = ", ".join(sorted(datasetLoaders.keys()))
        msg = f"不支持的数据集 '{name}'，支持的数据集: {supportedNames}"
        raise ValueError(msg)

    sklearnDataset = datasetLoaders[name]()

    return {
        "data": sklearnDataset.data,
        "target": sklearnDataset.target,
        "feature_names": list(sklearnDataset.feature_names),
        "n_samples": int(sklearnDataset.data.shape[0]),
        "n_features": int(sklearnDataset.data.shape[1]),
    }


def split_dataset(data, target, test_size=0.2, random_state=42):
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
    if not 0 < test_size < 1:
        msg = f"test_size 必须在 (0, 1) 范围内，当前值: {test_size}"
        raise ValueError(msg)

    xTrain, xTest, yTrain, yTest = train_test_split(data, target, test_size=test_size, random_state=random_state)
    return xTrain, xTest, yTrain, yTest


def get_dataset_summary(dataset):
    """生成数据集摘要信息的字符串。

    格式: "Dataset: {n_samples} samples, {n_features} features, {n_classes} classes"

    Args:
        dataset: load_dataset 返回的字典

    Returns:
        摘要字符串
    """
    nSamples = dataset["n_samples"]
    nFeatures = dataset["n_features"]
    nClasses = len(np.unique(dataset["target"]))
    return f"Dataset: {nSamples} samples, {nFeatures} features, {nClasses} classes"
