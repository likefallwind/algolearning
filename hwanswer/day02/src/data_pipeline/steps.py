"""管道步骤定义模块。"""

import logging
from abc import ABC, abstractmethod

import pandas as pd
from pydantic import ValidationError

from data_pipeline.schema import RawRecord

logger = logging.getLogger(__name__)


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
        """校验每行数据，保留有效记录。"""
        valid_rows: list[int] = []
        invalid_count = 0

        for idx, row in data.iterrows():
            try:
                RawRecord(**row.to_dict())
                valid_rows.append(int(idx))
            except ValidationError as e:
                invalid_count += 1
                logger.warning("第 %s 行数据校验失败: %s", idx, e)

        if invalid_count > 0:
            logger.info("数据校验完成: %d 条有效, %d 条无效已丢弃",
                        len(valid_rows), invalid_count)

        return data.loc[valid_rows].reset_index(drop=True)


class CleaningStep(PipelineStep):
    """数据清洗步骤。

    清洗规则:
    - 去除 name 字段首尾空格
    - 将 category 转为大写
    - income 保留两位小数
    """

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        """执行清洗操作。"""
        result = data.copy()
        result["name"] = result["name"].str.strip()
        result["category"] = result["category"].str.upper()
        result["income"] = result["income"].round(2)
        return result


class EnrichmentStep(PipelineStep):
    """数据增强步骤。

    增强规则:
    - 根据 age 添加 age_group 字段:
      - age < 30: "young"
      - 30 <= age <= 50: "middle"
      - age > 50: "senior"
    """

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        """添加 age_group 字段。"""
        result = data.copy()
        result["age_group"] = result["age"].apply(self._classify_age)
        return result

    @staticmethod
    def _classify_age(age: int) -> str:
        """根据年龄分类。"""
        if age < 30:
            return "young"
        if age <= 50:
            return "middle"
        return "senior"
