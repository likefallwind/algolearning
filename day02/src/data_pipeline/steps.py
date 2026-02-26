"""管道步骤定义模块。"""

from abc import ABC, abstractmethod

import pandas as pd


class PipelineStep(ABC):
    """管道步骤基类。"""

    @abstractmethod
    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        """处理数据并返回处理后的 DataFrame。"""
        ...


class ValidationStep(PipelineStep):
    """数据校验步骤。

    使用 Pydantic RawRecord 模型校验每条记录。
    有效记录保留，无效记录记录到日志并丢弃。
    """

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        # TODO: 实现数据校验
        # 提示: 遍历每行，用 RawRecord 校验，捕获 ValidationError
        # 提示: 使用 logging 记录无效记录数量
        raise NotImplementedError("请实现 ValidationStep")


class CleaningStep(PipelineStep):
    """数据清洗步骤。

    清洗规则:
    - 去除 name 字段首尾空格
    - 将 category 转为大写
    - income 保留两位小数
    """

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        # TODO: 实现数据清洗
        raise NotImplementedError("请实现 CleaningStep")


class EnrichmentStep(PipelineStep):
    """数据增强步骤。

    增强规则:
    - 根据 age 添加 age_group 字段:
      - age < 30: "young"
      - 30 <= age <= 50: "middle"
      - age > 50: "senior"
    """

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        # TODO: 实现数据增强
        raise NotImplementedError("请实现 EnrichmentStep")
