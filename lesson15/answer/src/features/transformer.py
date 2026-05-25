from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


class DebtIncomeFeatureEngineer(BaseEstimator, TransformerMixin):
    def __init__(self, lower_percentile: float = 1.0, upper_percentile: float = 99.0) -> None:
        self.lower_percentile = lower_percentile
        self.upper_percentile = upper_percentile

    def fit(self, X: pd.DataFrame, y: object = None) -> "DebtIncomeFeatureEngineer":
        self.income_lower_bound_ = float(np.percentile(X["annual_income"], self.lower_percentile))
        self.income_upper_bound_ = float(np.percentile(X["annual_income"], self.upper_percentile))
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        result = X.copy()
        result["annual_income"] = result["annual_income"].clip(
            self.income_lower_bound_,
            self.income_upper_bound_,
        )
        result["income_debt_ratio"] = result["annual_income"] / (result["loan_amount"] + 1)
        result["credit_employment_score"] = result["credit_score"] * np.log1p(
            result["employment_years"]
        )
        return result


def build_feature_pipeline() -> Pipeline:
    numeric = [
        "annual_income",
        "debt_to_income",
        "credit_score",
        "employment_years",
        "loan_amount",
        "income_debt_ratio",
        "credit_employment_score",
    ]
    categorical = ["loan_purpose"]
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", Pipeline([("imputer", SimpleImputer()), ("scaler", StandardScaler())]), numeric),
            (
                "cat",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical,
            ),
        ]
    )
    return Pipeline(
        [
            ("derived_features", DebtIncomeFeatureEngineer()),
            ("preprocessor", preprocessor),
        ]
    )

