"""数据处理管道模块。"""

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
        """初始化管道。"""
        self.steps = steps

    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        """依次执行所有步骤。"""
        result = data
        for step in self.steps:
            logger.info("执行步骤: %s, 输入行数: %d",
                        step.__class__.__name__, len(result))
            result = step.process(result)
            logger.info("步骤 %s 完成, 输出行数: %d",
                        step.__class__.__name__, len(result))
        return result


def create_default_pipeline() -> DataPipeline:
    """创建默认管道: Validation → Cleaning → Enrichment。"""
    return DataPipeline([
        ValidationStep(),
        CleaningStep(),
        EnrichmentStep(),
    ])
