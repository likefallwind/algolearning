"""管道组装 - 参考答案。"""

import logging

import pandas as pd

from data_pipeline.steps import (
    CleaningStep,
    EnrichmentStep,
    PipelineStep,
    ValidationStep,
)

logger = logging.getLogger(__name__)


class DataPipeline:
    """数据处理管道。"""

    def __init__(self, steps: list[PipelineStep]) -> None:
        self.steps = steps

    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        result = data.copy()
        for i, step in enumerate(self.steps):
            step_name = type(step).__name__
            before_count = len(result)
            result = step.process(result)
            after_count = len(result)
            logger.info(
                "步骤 %d/%d [%s]: %d → %d 条记录",
                i + 1, len(self.steps), step_name, before_count, after_count,
            )
        return result


def create_default_pipeline() -> DataPipeline:
    """创建默认管道。"""
    return DataPipeline(
        steps=[
            ValidationStep(),
            CleaningStep(),
            EnrichmentStep(),
        ]
    )
