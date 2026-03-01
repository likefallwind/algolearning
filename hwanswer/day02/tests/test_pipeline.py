"""Day 02 测试 - 数据管道。"""

import pandas as pd
import pytest

from data_pipeline.pipeline import DataPipeline, create_default_pipeline
from data_pipeline.schema import CleanedRecord, RawRecord
from data_pipeline.steps import CleaningStep, EnrichmentStep, ValidationStep


# ============ 测试数据 ============

def make_valid_df() -> pd.DataFrame:
    """创建有效的测试数据。"""
    return pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"],
        "age": [25, 35, 55],
        "income": [50000.123, 60000.456, 70000.789],
        "category": ["A", "B", "C"],
    })


def make_mixed_df() -> pd.DataFrame:
    """创建混合有效和无效的测试数据。"""
    return pd.DataFrame({
        "id": [1, 2, 3, 4],
        "name": ["Alice", "", "Charlie", "David"],
        "age": [25, 35, -5, 55],
        "income": [50000.0, 60000.0, 70000.0, -100.0],
        "category": ["A", "B", "D", "C"],
    })


# ============ Schema 测试 ============

class TestRawRecord:
    """测试 RawRecord 模型。"""

    def test_valid_record(self) -> None:
        record = RawRecord(id=1, name="Alice", age=25, income=50000.0, category="A")
        assert record.name == "Alice"

    def test_invalid_age_negative(self) -> None:
        with pytest.raises(ValueError):
            RawRecord(id=1, name="Alice", age=-1, income=50000.0, category="A")

    def test_invalid_age_too_high(self) -> None:
        with pytest.raises(ValueError):
            RawRecord(id=1, name="Alice", age=200, income=50000.0, category="A")

    def test_invalid_income_negative(self) -> None:
        with pytest.raises(ValueError):
            RawRecord(id=1, name="Alice", age=25, income=-100.0, category="A")

    def test_invalid_category(self) -> None:
        with pytest.raises(ValueError):
            RawRecord(id=1, name="Alice", age=25, income=50000.0, category="D")

    def test_all_valid_categories(self) -> None:
        for cat in ["A", "B", "C"]:
            record = RawRecord(id=1, name="Test", age=25, income=100.0, category=cat)
            assert record.category == cat


class TestCleanedRecord:
    """测试 CleanedRecord 模型。"""

    def test_valid_cleaned_record(self) -> None:
        record = CleanedRecord(
            id=1, name="Alice", age=25, income=50000.0,
            category="A", age_group="young"
        )
        assert record.age_group == "young"


# ============ Steps 测试 ============

class TestValidationStep:
    """测试 ValidationStep。"""

    def test_valid_data_passes(self) -> None:
        step = ValidationStep()
        result = step.process(make_valid_df())
        assert len(result) == 3

    def test_invalid_data_filtered(self) -> None:
        step = ValidationStep()
        result = step.process(make_mixed_df())
        assert len(result) < len(make_mixed_df())


class TestCleaningStep:
    """测试 CleaningStep。"""

    def test_name_strip(self) -> None:
        df = pd.DataFrame({
            "id": [1], "name": ["  Alice  "], "age": [25],
            "income": [50000.123], "category": ["a"],
        })
        step = CleaningStep()
        result = step.process(df)
        assert result["name"].iloc[0] == "Alice"

    def test_category_upper(self) -> None:
        df = pd.DataFrame({
            "id": [1], "name": ["Alice"], "age": [25],
            "income": [50000.0], "category": ["a"],
        })
        step = CleaningStep()
        result = step.process(df)
        assert result["category"].iloc[0] == "A"

    def test_income_rounded(self) -> None:
        df = pd.DataFrame({
            "id": [1], "name": ["Alice"], "age": [25],
            "income": [50000.12345], "category": ["A"],
        })
        step = CleaningStep()
        result = step.process(df)
        assert result["income"].iloc[0] == 50000.12


class TestEnrichmentStep:
    """测试 EnrichmentStep。"""

    def test_young_group(self) -> None:
        df = pd.DataFrame({
            "id": [1], "name": ["Alice"], "age": [25],
            "income": [50000.0], "category": ["A"],
        })
        step = EnrichmentStep()
        result = step.process(df)
        assert result["age_group"].iloc[0] == "young"

    def test_middle_group(self) -> None:
        df = pd.DataFrame({
            "id": [1], "name": ["Bob"], "age": [40],
            "income": [60000.0], "category": ["B"],
        })
        step = EnrichmentStep()
        result = step.process(df)
        assert result["age_group"].iloc[0] == "middle"

    def test_senior_group(self) -> None:
        df = pd.DataFrame({
            "id": [1], "name": ["Charlie"], "age": [55],
            "income": [70000.0], "category": ["C"],
        })
        step = EnrichmentStep()
        result = step.process(df)
        assert result["age_group"].iloc[0] == "senior"

    def test_boundary_30(self) -> None:
        df = pd.DataFrame({
            "id": [1], "name": ["Edge"], "age": [30],
            "income": [50000.0], "category": ["A"],
        })
        step = EnrichmentStep()
        result = step.process(df)
        assert result["age_group"].iloc[0] == "middle"

    def test_boundary_50(self) -> None:
        df = pd.DataFrame({
            "id": [1], "name": ["Edge"], "age": [50],
            "income": [50000.0], "category": ["A"],
        })
        step = EnrichmentStep()
        result = step.process(df)
        assert result["age_group"].iloc[0] == "middle"


# ============ Pipeline 测试 ============

class TestDataPipeline:
    """测试 DataPipeline。"""

    def test_empty_pipeline(self) -> None:
        pipeline = DataPipeline(steps=[])
        result = pipeline.run(make_valid_df())
        assert len(result) == 3

    def test_single_step(self) -> None:
        pipeline = DataPipeline(steps=[EnrichmentStep()])
        result = pipeline.run(make_valid_df())
        assert "age_group" in result.columns

    def test_default_pipeline(self) -> None:
        pipeline = create_default_pipeline()
        result = pipeline.run(make_valid_df())
        assert "age_group" in result.columns
        assert len(result) == 3
