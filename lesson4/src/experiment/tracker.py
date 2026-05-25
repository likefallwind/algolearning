"""实验追踪模块。"""

from __future__ import annotations

from typing import Any


class ExperimentTracker:
    """封装实验追踪的抽象层。

    基于 MLflow 实现，但通过抽象层可以替换为其他追踪工具。

    使用示例:
        tracker = ExperimentTracker("my_experiment")
        tracker.start_run("run_001")
        tracker.log_params({"lr": 0.01})
        tracker.log_metrics({"accuracy": 0.95})
        tracker.end_run()
    """

    def __init__(self, experiment_name: str) -> None:
        """初始化追踪器。

        Args:
            experiment_name: 实验名称
        """
        # TODO: 初始化 MLflow experiment
        raise NotImplementedError("请实现 __init__")

    def start_run(self, run_name: str | None = None) -> None:
        """开始一次实验运行。

        Args:
            run_name: 可选的运行名称
        """
        # TODO: 调用 mlflow.start_run
        raise NotImplementedError("请实现 start_run")

    def log_params(self, params: dict[str, Any]) -> None:
        """记录参数。"""
        # TODO: 调用 mlflow.log_params
        raise NotImplementedError("请实现 log_params")

    def log_metrics(
        self, metrics: dict[str, float], step: int | None = None
    ) -> None:
        """记录指标。"""
        # TODO: 调用 mlflow.log_metrics
        raise NotImplementedError("请实现 log_metrics")

    def log_artifact(self, filepath: str) -> None:
        """记录工件文件。"""
        # TODO: 调用 mlflow.log_artifact
        raise NotImplementedError("请实现 log_artifact")

    def end_run(self) -> None:
        """结束当前运行。"""
        # TODO: 调用 mlflow.end_run
        raise NotImplementedError("请实现 end_run")
