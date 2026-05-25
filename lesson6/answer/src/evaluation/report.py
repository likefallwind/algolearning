"""模型评估报告生成模块。"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix


class ReportGenerator:
    """生成 Markdown 格式的模型评估报告。"""

    def __init__(self, output_dir: str | Path = "reports") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self, model_name: str, y_true: np.ndarray, y_pred: np.ndarray, metrics: dict[str, float]
    ) -> str:
        """生成评估报告，返回报告文件路径。"""
        report_path = self.output_dir / f"{model_name}_report.md"
        
        lines = [
            f"# Model Evaluation Report: {model_name}",
            "",
            "## Metrics Summary",
            "",
            "| Metric | Value |",
            "|--------|-------|",
        ]
        
        for name, value in metrics.items():
            lines.append(f"| {name.capitalize()} | {value:.4f} |")
            
        lines.append("")
        
        confusion_matrix_path = self.output_dir / f"{model_name}_cm.png"
        self.plot_confusion_matrix(y_true, y_pred, confusion_matrix_path)
        
        lines.extend([
            "## Confusion Matrix",
            "",
            f"![Confusion Matrix]({confusion_matrix_path.name})",
        ])
        
        with open(report_path, "w") as f:
            f.write("\n".join(lines))
            
        return str(report_path)

    def plot_confusion_matrix(
        self, y_true: np.ndarray, y_pred: np.ndarray, output_path: str | Path
    ) -> None:
        """绘制并保存混淆矩阵图片。"""
        cm = confusion_matrix(y_true, y_pred)
        disp = ConfusionMatrixDisplay(confusion_matrix=cm)
        disp.plot()
        plt.savefig(output_path)
        plt.close()
