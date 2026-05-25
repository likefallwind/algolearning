from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Protocol

import pandas as pd
from pydantic import ValidationError

from data.schema import LoanApplication

logger = logging.getLogger(__name__)


class PipelineStep(Protocol):
    def process(self, df: pd.DataFrame) -> pd.DataFrame: ...


class ValidationStep:
    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        valid_rows: list[dict] = []
        for record in df.to_dict(orient="records"):
            try:
                valid_rows.append(LoanApplication(**record).model_dump())
            except ValidationError as exc:
                logger.warning("Dropped invalid record: %s", exc)
        return pd.DataFrame(valid_rows)


class MissingValueStep:
    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        for column in result.columns:
            if result[column].isnull().sum() == 0:
                continue
            if pd.api.types.is_numeric_dtype(result[column]):
                result[column] = result[column].fillna(result[column].median())
            else:
                mode = result[column].mode(dropna=True)
                fill_value = mode.iloc[0] if not mode.empty else "unknown"
                result[column] = result[column].fillna(fill_value)
        return result


class OutlierClipStep:
    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        for column in result.select_dtypes(include="number").columns:
            q1 = result[column].quantile(0.25)
            q3 = result[column].quantile(0.75)
            iqr = q3 - q1
            if iqr == 0:
                lower = upper = result[column].median()
            else:
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr
            result[column] = result[column].clip(lower, upper)
        return result


@dataclass
class DataPipeline:
    steps: list[PipelineStep]

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        for step in self.steps:
            before = len(result)
            result = step.process(result)
            logger.info("%s: %s -> %s rows", step.__class__.__name__, before, len(result))
        return result
