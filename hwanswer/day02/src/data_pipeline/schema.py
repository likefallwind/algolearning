"""数据模型定义模块。"""

from pydantic import BaseModel, Field, field_validator


class RawRecord(BaseModel):
    """原始数据记录（CSV 中一行）。"""

    id: int
    name: str = Field(min_length=1)
    age: int = Field(ge=0, le=150)
    income: float = Field(ge=0)
    category: str

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        """校验 category 只能是 A/B/C。"""
        valid_categories = {"A", "B", "C"}
        if v.upper() not in valid_categories:
            msg = f"无效类别: {v}, 支持: {valid_categories}"
            raise ValueError(msg)
        return v

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """校验 name 非空。"""
        if not v.strip():
            msg = "name 不能为空"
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

    @field_validator("age_group")
    @classmethod
    def validate_age_group(cls, v: str) -> str:
        """校验 age_group 值。"""
        valid_groups = {"young", "middle", "senior"}
        if v not in valid_groups:
            msg = f"无效年龄组: {v}, 支持: {valid_groups}"
            raise ValueError(msg)
        return v
