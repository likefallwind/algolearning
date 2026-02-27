"""实验追踪模块。"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class ExperimentTracker:
    """封装实验追踪的抽象层。"""

    def __init__(self, experiment_name: str) -> None:
        self.experiment_name = experiment_name
        self._current_run: str | None = None
        self._params: dict[str, Any] = {}
        self._metrics: dict[str, float] = {}
        logger.info("实验追踪器初始化: %s", experiment_name)

    def start_run(self, run_name: str | None = None) -> None:
        """开始一次实验运行。"""
        self._current_run = run_name or "default_run"
        self._params = {}
        self._metrics = {}
        logger.info("开始运行: %s", self._current_run)

    def log_params(self, params: dict[str, Any]) -> None:
        """记录参数。"""
        self._params.update(params)
        logger.info("记录参数: %s", params)

    def log_metrics(self, metrics: dict[str, float]) -> None:
        """记录指标。"""
        self._metrics.update(metrics)
        logger.info("记录指标: %s", metrics)

    def end_run(self) -> None:
        """结束当前运行。"""
        logger.info("运行结束: %s, 指标: %s", self._current_run, self._metrics)
        self._current_run = None

    def save_results(self, path: str | Path) -> None:
        """保存实验结果到 JSON 文件。"""
        results = {
            "experiment": self.experiment_name,
            "run": self._current_run,
            "params": self._params,
            "metrics": self._metrics,
        }
        filepath = Path(path)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w") as f:
            json.dump(results, f, indent=2)
