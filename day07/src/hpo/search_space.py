"""超参搜索空间定义模块。"""

from __future__ import annotations

from typing import Any


def get_search_space(model_type: str) -> dict[str, Any]:
    """获取指定模型类型的搜索空间定义。

    Args:
        model_type: 模型类型 ("random_forest", "gradient_boosting", "svm")

    Returns:
        搜索空间配置字典，每个 key 对应一个超参，值为 (type, args) 元组
        例如: {"n_estimators": ("int", 50, 500), "max_depth": ("int", 3, 15)}
    """
    # TODO: 定义搜索空间
    raise NotImplementedError("请实现 get_search_space")
