"""管道步骤 - 参考答案。"""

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
        ...


class ValidationStep(PipelineStep):
    """数据校验步骤。"""

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        valid_indices: list[int] = []
        n_invalid = 0

        for idx, row in data.iterrows():
            try:
                RawRecord(**row.to_dict())
                valid_indices.append(int(idx))  # type: ignore[arg-type]
            except ValidationError as e:
                n_invalid += 1
                logger.warning("记录 %s 校验失败: %s", idx, e.error_count())

        if n_invalid > 0:
            logger.info("共 %d 条无效记录被过滤", n_invalid)

        return data.loc[valid_indices].reset_index(drop=True)


class CleaningStep(PipelineStep):
    """数据清洗步骤。"""

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        result = data.copy()
        result["name"] = result["name"].str.strip()
        result["category"] = result["category"].str.upper()
        result["income"] = result["income"].round(2)
        return result


class EnrichmentStep(PipelineStep):
    """数据增强步骤。"""

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        result = data.copy()

        def classify_age(age: int) -> str:
            if age < 30:
                return "young"
            elif age <= 50:
                return "middle"
            else:
                return "senior"

        result["age_group"] = result["age"].apply(classify_age)
        return result
