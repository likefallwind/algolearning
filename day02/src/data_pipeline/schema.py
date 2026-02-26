"""数据模型定义模块。"""

from pydantic import BaseModel, Field


class RawRecord(BaseModel):
    """原始数据记录。

    字段约束:
    - id: 唯一标识
    - name: 非空字符串
    - age: 0-150 之间的整数
    - income: 非负浮点数
    - category: 只能是 "A", "B", "C"
    """

    # TODO: 定义字段，添加 Field 约束
    # TODO: 添加 category 的 field_validator
    ...


class CleanedRecord(BaseModel):
    """清洗后的数据记录。

    在 RawRecord 的基础上增加:
    - age_group: 根据年龄分组 ("young"/<30, "middle"/30-50, "senior"/>50)
    """

    # TODO: 定义字段
    ...
