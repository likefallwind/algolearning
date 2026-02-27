"""超参搜索空间定义模块。"""

from __future__ import annotations

from typing import Any


def get_search_space(model_type: str) -> dict[str, Any]:
    """获取指定模型类型的搜索空间。

    Raises:
        ValueError: 如果模型类型不支持
    """
    spaces: dict[str, dict[str, Any]] = {
        "random_forest": {
            "n_estimators": {"type": "int", "low": 50, "high": 500},
            "max_depth": {"type": "int", "low": 3, "high": 15},
            "min_samples_split": {"type": "int", "low": 2, "high": 20},
            "min_samples_leaf": {"type": "int", "low": 1, "high": 10},
        },
        "gradient_boosting": {
            "n_estimators": {"type": "int", "low": 50, "high": 500},
            "max_depth": {"type": "int", "low": 3, "high": 10},
            "learning_rate": {"type": "float", "low": 1e-4, "high": 1e-1, "log": True},
            "subsample": {"type": "float", "low": 0.5, "high": 1.0},
        },
    }

    if model_type not in spaces:
        supported = ", ".join(sorted(spaces.keys()))
        msg = f"不支持的模型类型: {model_type}，支持: {supported}"
        raise ValueError(msg)

    return spaces[model_type]
