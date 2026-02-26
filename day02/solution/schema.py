"""数据模型定义 - 参考答案。"""

from pydantic import BaseModel, Field, field_validator


class RawRecord(BaseModel):
    """原始数据记录。"""

    id: int
    name: str = Field(min_length=1)
    age: int = Field(ge=0, le=150)
    income: float = Field(ge=0)
    category: str

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        valid = {"A", "B", "C"}
        if v.upper() not in valid:
            msg = f"无效类别: {v}, 支持: {valid}"
            raise ValueError(msg)
        return v


class CleanedRecord(BaseModel):
    """清洗后的数据记录。"""

    id: int
    name: str
    age: int
    income: float
    category: str
    age_group: str
