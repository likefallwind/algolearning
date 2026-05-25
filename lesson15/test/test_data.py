"""Day 15 大作业 - 测试：数据验证与 ETL 管道 (Day 02)。

测试范围：
- LoanApplication Pydantic Schema 的字段校验与自定义验证器
- PipelineStep 子类（ValidationStep / MissingValueStep / OutlierClipStep）
- DataPipeline 的 run() 编排逻辑与日志记录

验收要点：
- 非法字段应触发 ValidationError
- ETL 管道输出行数 <= 输入行数（违规记录被丢弃）
- 输出 DataFrame 不含 NaN
"""

import numpy as np
import pandas as pd
import pytest
from pydantic import ValidationError

from data.schema import LoanApplication
from data.pipeline import DataPipeline, MissingValueStep, OutlierClipStep, ValidationStep


# ──────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────

@pytest.fixture
def valid_record() -> dict:
    """合法的贷款申请记录。"""
    return {
        "applicant_id": 1001,
        "annual_income": 80000.0,
        "debt_to_income": 0.30,
        "credit_score": 720,
        "employment_years": 5,
        "loan_amount": 20000.0,
        "loan_purpose": "car",
        "default_risk": "low",
    }


@pytest.fixture
def raw_dataframe() -> pd.DataFrame:
    """含正常记录、缺失值记录、异常值记录的混合数据集（20 条）。"""
    np.random.seed(42)
    n = 20
    data = {
        "applicant_id": list(range(1, n + 1)),
        "annual_income": np.random.uniform(20000, 200000, n).tolist(),
        "debt_to_income": np.random.uniform(0.0, 1.0, n).tolist(),
        "credit_score": np.random.randint(300, 851, n).tolist(),
        "employment_years": np.random.randint(0, 30, n).tolist(),
        "loan_amount": np.random.uniform(1000, 100000, n).tolist(),
        "loan_purpose": np.random.choice(
            ["mortgage", "car", "education", "personal"], n
        ).tolist(),
        "default_risk": np.random.choice(["low", "medium", "high"], n).tolist(),
    }
    df = pd.DataFrame(data)
    # 手动插入缺失值
    df.loc[2, "annual_income"] = np.nan
    df.loc[5, "credit_score"] = np.nan
    # 手动插入离群值
    df.loc[8, "annual_income"] = 9_999_999.0
    df.loc[9, "annual_income"] = -1.0  # 负数，非法值
    df.loc[10, "credit_score"] = 290.0  # 低于 300，非法值
    return df


# ──────────────────────────────────────────────
# LoanApplication Schema 测试
# ──────────────────────────────────────────────

class TestLoanApplicationSchema:
    """测试 Pydantic Schema 的字段约束。"""

    def test_valid_record_passes(self, valid_record: dict) -> None:
        """合法记录应成功解析，不应抛出异常。"""
        app = LoanApplication(**valid_record)
        assert app.applicant_id == 1001
        assert app.loan_purpose == "car"

    def test_negative_income_rejected(self, valid_record: dict) -> None:
        """annual_income <= 0 应触发 ValidationError。"""
        valid_record["annual_income"] = -1000.0
        with pytest.raises(ValidationError):
            LoanApplication(**valid_record)

    def test_zero_income_rejected(self, valid_record: dict) -> None:
        """annual_income == 0 应触发 ValidationError。"""
        valid_record["annual_income"] = 0.0
        with pytest.raises(ValidationError):
            LoanApplication(**valid_record)

    def test_debt_ratio_out_of_range(self, valid_record: dict) -> None:
        """debt_to_income > 1 应触发 ValidationError。"""
        valid_record["debt_to_income"] = 1.5
        with pytest.raises(ValidationError):
            LoanApplication(**valid_record)

    def test_credit_score_too_low(self, valid_record: dict) -> None:
        """credit_score < 300 应触发 ValidationError。"""
        valid_record["credit_score"] = 299
        with pytest.raises(ValidationError):
            LoanApplication(**valid_record)

    def test_credit_score_too_high(self, valid_record: dict) -> None:
        """credit_score > 850 应触发 ValidationError。"""
        valid_record["credit_score"] = 851
        with pytest.raises(ValidationError):
            LoanApplication(**valid_record)

    def test_negative_employment_years(self, valid_record: dict) -> None:
        """employment_years < 0 应触发 ValidationError。"""
        valid_record["employment_years"] = -1
        with pytest.raises(ValidationError):
            LoanApplication(**valid_record)

    def test_invalid_loan_purpose(self, valid_record: dict) -> None:
        """loan_purpose 不在枚举列表中应触发 ValidationError。"""
        valid_record["loan_purpose"] = "vacation"
        with pytest.raises(ValidationError):
            LoanApplication(**valid_record)

    def test_invalid_default_risk(self, valid_record: dict) -> None:
        """default_risk 不在 low/medium/high 中应触发 ValidationError。"""
        valid_record["default_risk"] = "critical"
        with pytest.raises(ValidationError):
            LoanApplication(**valid_record)

    def test_string_to_float_coercion(self, valid_record: dict) -> None:
        """Pydantic 应自动将可兼容字符串"80000"转为 float 80000.0。"""
        valid_record["annual_income"] = "80000"
        app = LoanApplication(**valid_record)
        assert isinstance(app.annual_income, float)
        assert app.annual_income == 80000.0


# ──────────────────────────────────────────────
# PipelineStep 单元测试
# ──────────────────────────────────────────────

class TestValidationStep:
    """测试 ValidationStep：过滤掉校验不通过的记录。"""

    def test_filters_invalid_rows(self) -> None:
        """含 annual_income < 0 和 credit_score < 300 的行应被过滤。"""
        df = pd.DataFrame({
            "applicant_id": [1, 2, 3, 4],
            "annual_income": [50000.0, -100.0, 80000.0, 60000.0],
            "debt_to_income": [0.3, 0.2, 0.4, 0.5],
            "credit_score": [700, 750, 290, 650],
            "employment_years": [5, 3, 2, 7],
            "loan_amount": [10000.0, 15000.0, 20000.0, 12000.0],
            "loan_purpose": ["car", "personal", "education", "mortgage"],
            "default_risk": ["low", "medium", "high", "low"],
        })
        step = ValidationStep()
        result = step.process(df)
        # row 1 (income < 0) 和 row 2 (score < 300) 应被过滤
        assert len(result) == 2
        assert all(result["annual_income"] > 0)
        assert all(result["credit_score"] >= 300)

    def test_valid_only_dataframe_unchanged(self, valid_record: dict) -> None:
        """全部合法记录的 DataFrame，行数不应减少。"""
        df = pd.DataFrame([valid_record, valid_record])
        step = ValidationStep()
        result = step.process(df)
        assert len(result) == 2


class TestMissingValueStep:
    """测试 MissingValueStep：中位数或众数填充缺失值。"""

    def test_fills_numeric_missing(self) -> None:
        """数值列的 NaN 应被填充（不应有残余缺失值）。"""
        df = pd.DataFrame({
            "annual_income": [50000.0, np.nan, 80000.0, 60000.0],
            "credit_score": [700.0, 750.0, np.nan, 650.0],
            "debt_to_income": [0.3, 0.2, 0.4, 0.5],
        })
        step = MissingValueStep()
        result = step.process(df)
        assert result.isnull().sum().sum() == 0

    def test_fills_categorical_missing(self) -> None:
        """类别列的 NaN 应被填充。"""
        df = pd.DataFrame({
            "annual_income": [50000.0, 80000.0],
            "loan_purpose": ["car", None],
            "default_risk": [None, "low"],
        })
        step = MissingValueStep()
        result = step.process(df)
        assert result["loan_purpose"].isnull().sum() == 0
        assert result["default_risk"].isnull().sum() == 0

    def test_no_missing_dataframe_unchanged(self) -> None:
        """无缺失值的 DataFrame 行数和列数不应改变。"""
        df = pd.DataFrame({
            "annual_income": [50000.0, 80000.0],
            "credit_score": [700.0, 720.0],
        })
        step = MissingValueStep()
        result = step.process(df)
        assert result.shape == df.shape


class TestOutlierClipStep:
    """测试 OutlierClipStep：IQR 裁剪数值极端值。"""

    def test_clips_extreme_values(self) -> None:
        """极端高值和低值应被裁剪到 IQR 边界范围内。"""
        values = [100.0] * 8 + [100_000.0, -100_000.0]
        df = pd.DataFrame({"annual_income": values})
        step = OutlierClipStep()
        result = step.process(df)
        assert result["annual_income"].max() < 100_000.0
        assert result["annual_income"].min() > -100_000.0

    def test_normal_data_unchanged(self) -> None:
        """正常范围数据的均值不应因裁剪而发生显著偏移（<5%）。"""
        np.random.seed(42)
        values = np.random.normal(50000, 5000, 100).tolist()
        df = pd.DataFrame({"annual_income": values})
        original_mean = df["annual_income"].mean()
        step = OutlierClipStep()
        result = step.process(df)
        clipped_mean = result["annual_income"].mean()
        assert abs(clipped_mean - original_mean) / original_mean < 0.05


# ──────────────────────────────────────────────
# DataPipeline 集成测试
# ──────────────────────────────────────────────

class TestDataPipeline:
    """测试 DataPipeline 的编排与组合能力。"""

    def test_pipeline_reduces_rows(self, raw_dataframe: pd.DataFrame) -> None:
        """含非法记录的原始 DataFrame 经过 ValidationStep 后行数应减少。"""
        pipeline = DataPipeline(steps=[ValidationStep()])
        result = pipeline.run(raw_dataframe.copy())
        assert len(result) < len(raw_dataframe)

    def test_full_pipeline_no_missing(self, raw_dataframe: pd.DataFrame) -> None:
        """完整 ETL 管道（Validate → FillMissing → Clip）输出不含缺失值。"""
        pipeline = DataPipeline(steps=[
            ValidationStep(),
            MissingValueStep(),
            OutlierClipStep(),
        ])
        result = pipeline.run(raw_dataframe.copy())
        assert result.isnull().sum().sum() == 0

    def test_pipeline_output_rows_leq_input(self, raw_dataframe: pd.DataFrame) -> None:
        """管道输出行数必须 <= 输入行数（不应凭空增加记录）。"""
        pipeline = DataPipeline(steps=[
            ValidationStep(),
            MissingValueStep(),
        ])
        result = pipeline.run(raw_dataframe.copy())
        assert len(result) <= len(raw_dataframe)

    def test_empty_pipeline_returns_copy(self, raw_dataframe: pd.DataFrame) -> None:
        """空步骤的管道应原样返回数据（行列数不变）。"""
        pipeline = DataPipeline(steps=[])
        result = pipeline.run(raw_dataframe.copy())
        assert result.shape == raw_dataframe.shape
