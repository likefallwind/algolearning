from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class LoanApplication(BaseModel):
    applicant_id: int
    annual_income: float = Field(gt=0)
    debt_to_income: float = Field(ge=0, le=1)
    credit_score: int = Field(ge=300, le=850)
    employment_years: int = Field(ge=0)
    loan_amount: float = Field(gt=0)
    loan_purpose: Literal["mortgage", "car", "education", "personal"]
    default_risk: Literal["low", "medium", "high"] | None = None

