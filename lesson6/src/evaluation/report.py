"""评估报告生成模块。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


class ReportGenerator:
    """生成 Markdown 格式的模型评估报告。

    包含:
    - 评估指标汇总表
    - 混淆矩阵可视化
    - 多模型对比（可选）
    """

    def __init__(self, output_dir: str | Path = "reports") -> None:
        # TODO: 实现初始化
        raise NotImplementedError

    def generate(
        self,
        model_name: str,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        metrics: dict[str, float],
    ) -> str:
        """生成评估报告。

        Returns:
            报告文件路径
        """
        # TODO: 生成 Markdown 报告
        raise NotImplementedError

    def plot_confusion_matrix(
        self, y_true: np.ndarray, y_pred: np.ndarray, output_path: str | Path
    ) -> None:
        """绘制并保存混淆矩阵。"""
        # TODO: 使用 matplotlib 绘制
        raise NotImplementedError
