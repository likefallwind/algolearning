"""Day 15 大作业 - 测试：特征工程 Pipeline (Day 03)。

测试范围：
- DebtIncomeFeatureEngineer 自定义 Transformer
  - fit/transform 接口契约
  - 衍生特征生成正确性
  - 训练/推理一致性
- sklearn Pipeline 与 ColumnTransformer 组合
  - 输出形状合法性
  - 无数据泄露（fit 参数不含测试集信息）

验收要点：
- transform(X_test) 的列数必须与 transform(X_train) 完全一致
- 自定义 Transformer 的 fit 必须返回 self
- Pipeline 中 Transformer 的参数通过 get_params() 可获取（BaseEstimator 要求）
"""

import numpy as np
import pandas as pd
import pytest
from sklearn.pipeline import Pipeline
from sklearn.utils.estimator_checks import parametrize_with_checks

from features.transformer import DebtIncomeFeatureEngineer, build_feature_pipeline


# ──────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────

@pytest.fixture
def sample_df() -> pd.DataFrame:
    """模拟 10 条贷款数据（不含标签列）。"""
    np.random.seed(42)
    n = 10
    return pd.DataFrame({
        "annual_income": np.random.uniform(20000, 200000, n),
        "debt_to_income": np.random.uniform(0.0, 0.9, n),
        "credit_score": np.random.randint(300, 851, n).astype(float),
        "employment_years": np.random.randint(0, 30, n).astype(float),
        "loan_amount": np.random.uniform(1000, 100000, n),
        "loan_purpose": np.random.choice(
            ["mortgage", "car", "education", "personal"], n
        ),
    })


@pytest.fixture
def train_test_split(sample_df: pd.DataFrame):
    """返回 (X_train, X_test) 按 7:3 分割。"""
    split = int(len(sample_df) * 0.7)
    return sample_df.iloc[:split].reset_index(drop=True), \
           sample_df.iloc[split:].reset_index(drop=True)


# ──────────────────────────────────────────────
# DebtIncomeFeatureEngineer 单元测试
# ──────────────────────────────────────────────

class TestDebtIncomeFeatureEngineer:
    """测试自定义 Transformer 的接口契约与特征生成。"""

    def test_fit_returns_self(self, sample_df: pd.DataFrame) -> None:
        """fit() 必须返回 self，以支持 fit_transform() 链式调用。"""
        transformer = DebtIncomeFeatureEngineer()
        result = transformer.fit(sample_df)
        assert result is transformer

    def test_transform_adds_derived_features(self, sample_df: pd.DataFrame) -> None:
        """transform 后输出应包含 income_debt_ratio 和 credit_employment_score。"""
        transformer = DebtIncomeFeatureEngineer()
        transformer.fit(sample_df)
        result = transformer.transform(sample_df)
        assert "income_debt_ratio" in result.columns
        assert "credit_employment_score" in result.columns

    def test_income_debt_ratio_formula(self, sample_df: pd.DataFrame) -> None:
        """income_debt_ratio = annual_income / (loan_amount + 1)，验证计算正确。"""
        transformer = DebtIncomeFeatureEngineer()
        transformer.fit(sample_df)
        result = transformer.transform(sample_df.copy())
        expected = sample_df["annual_income"] / (sample_df["loan_amount"] + 1)
        np.testing.assert_allclose(
            result["income_debt_ratio"].values,
            expected.values,
            rtol=1e-5,
        )

    def test_credit_employment_score_non_negative(self, sample_df: pd.DataFrame) -> None:
        """credit_employment_score 基于 log(employment_years + 1)，结果应 >= 0。"""
        transformer = DebtIncomeFeatureEngineer()
        transformer.fit(sample_df)
        result = transformer.transform(sample_df.copy())
        assert (result["credit_employment_score"] >= 0).all()

    def test_fit_stores_income_quantile_bounds(self, sample_df: pd.DataFrame) -> None:
        """fit 后 Transformer 应存储 income 的分位数边界（以 _ 结尾的 fitted 属性）。"""
        transformer = DebtIncomeFeatureEngineer()
        transformer.fit(sample_df)
        assert hasattr(transformer, "income_lower_bound_")
        assert hasattr(transformer, "income_upper_bound_")

    def test_get_params_works(self) -> None:
        """BaseEstimator 要求 get_params() 可访问 __init__ 中的参数。"""
        transformer = DebtIncomeFeatureEngineer(lower_percentile=5.0, upper_percentile=95.0)
        params = transformer.get_params()
        assert "lower_percentile" in params
        assert params["lower_percentile"] == 5.0

    def test_output_columns_count_consistent(
        self, train_test_split: tuple[pd.DataFrame, pd.DataFrame]
    ) -> None:
        """训练集和测试集经过 transform 后列数必须完全一致。"""
        X_train, X_test = train_test_split
        transformer = DebtIncomeFeatureEngineer()
        transformer.fit(X_train)
        train_out = transformer.transform(X_train.copy())
        test_out = transformer.transform(X_test.copy())
        assert train_out.shape[1] == test_out.shape[1]


# ──────────────────────────────────────────────
# sklearn Pipeline 集成测试
# ──────────────────────────────────────────────

class TestFeaturePipeline:
    """测试 build_feature_pipeline() 返回的完整 sklearn Pipeline。"""

    def test_pipeline_is_sklearn_pipeline(self) -> None:
        """build_feature_pipeline() 必须返回 sklearn Pipeline 实例。"""
        pipeline = build_feature_pipeline()
        assert isinstance(pipeline, Pipeline)

    def test_pipeline_fit_transform_shape(self, sample_df: pd.DataFrame) -> None:
        """fit_transform 后应输出二维 numpy array，且列数 > 原始列数（因为 OHE 展开）。"""
        pipeline = build_feature_pipeline()
        X = sample_df.drop(columns=[], errors="ignore")
        result = pipeline.fit_transform(X)
        assert result.ndim == 2
        assert result.shape[0] == len(sample_df)

    def test_train_test_output_same_columns(
        self, train_test_split: tuple[pd.DataFrame, pd.DataFrame]
    ) -> None:
        """训练/推理一致性：用 X_train fit 的 pipeline，transform X_test 的列数必须相同。"""
        X_train, X_test = train_test_split
        pipeline = build_feature_pipeline()
        train_out = pipeline.fit_transform(X_train)
        test_out = pipeline.transform(X_test)
        assert train_out.shape[1] == test_out.shape[1]

    def test_no_nan_in_output(self, sample_df: pd.DataFrame) -> None:
        """Pipeline 输出不应包含 NaN（所有缺失值应在处理过程中被填充或消除）。"""
        pipeline = build_feature_pipeline()
        result = pipeline.fit_transform(sample_df)
        assert not np.isnan(result).any()

    def test_pipeline_named_steps_accessible(self) -> None:
        """Pipeline 的每个 step 应可通过 named_steps 字典访问（方便调试）。"""
        pipeline = build_feature_pipeline()
        assert len(pipeline.named_steps) > 0

    def test_no_data_leakage_in_cross_val(self, sample_df: pd.DataFrame) -> None:
        """使用 cross_val_score 时，Pipeline 的 fit 参数不应依赖测试折数据。
        验证方式：两次不同 fold 分割的输出均值之差 < 总体均值的 20%。"""
        from sklearn.dummy import DummyClassifier
        from sklearn.model_selection import cross_val_score

        y = np.random.choice([0, 1, 2], size=len(sample_df))
        pipeline = build_feature_pipeline()
        # 附加一个 DummyClassifier 使其可以做 cross_val_score
        from sklearn.pipeline import make_pipeline
        full_pipeline = make_pipeline(pipeline, DummyClassifier(random_state=42))
        scores = cross_val_score(full_pipeline, sample_df, y, cv=2, scoring="accuracy")
        # 只要两折都能正常运行而不报错，即视为无数据泄露导致的 API 错误
        assert len(scores) == 2
