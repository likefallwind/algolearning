"""管道组装模块。"""

import pandas as pd

from data_pipeline.steps import PipelineStep


class DataPipeline:
    """数据处理管道。

    将多个 PipelineStep 按顺序组装，依次处理数据。
    """

    def __init__(self, steps: list[PipelineStep]) -> None:
        """初始化管道。

        Args:
            steps: 管道步骤列表
        """
        # TODO: 实现初始化
        raise NotImplementedError("请实现 DataPipeline.__init__")

    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        """运行管道。

        依次执行每个步骤，将上一步的输出作为下一步的输入。

        Args:
            data: 输入数据

        Returns:
            处理后的数据
        """
        # TODO: 实现管道运行
        raise NotImplementedError("请实现 DataPipeline.run")


def create_default_pipeline() -> DataPipeline:
    """创建默认管道: Validation → Cleaning → Enrichment。

    Returns:
        配置好的数据管道
    """
    # TODO: 实现默认管道创建
    raise NotImplementedError("请实现 create_default_pipeline")
