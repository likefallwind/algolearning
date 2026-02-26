# Day 02: 数据处理管道 🔄

## 🎯 学习目标

今天你将学会构建**可靠的数据处理管道**。在生产环境中，数据质量是模型性能的根基，一个健壮的数据管道需要能够处理脏数据、记录处理过程、并在数据异常时及时报警。

完成今天的作业后，你将掌握：
- 使用 Pydantic 做数据 Schema 定义与校验
- 设计 ETL（Extract-Transform-Load）数据处理流程
- 使用 Python `logging` 做结构化日志记录
- 编写覆盖正常和异常场景的单元测试

---

## 📚 知识讲解

### 1. 为什么需要数据验证？

在实验环境中，我们默认数据是干净的。但生产中数据会有各种问题：

```
❌ 缺失值：用户没填年龄
❌ 类型错误：价格字段传入 "N/A"
❌ 范围异常：年龄为 -5 或 999
❌ 格式不一致：日期格式 "2024-01-01" vs "01/01/2024"
```

**数据验证的核心原则**：Fail Fast — 在管道最前端就拒绝坏数据。

### 2. Pydantic — 优雅的数据校验

Pydantic 使用 Python 类型注解来定义数据模型，自动做类型转换和校验：

```python
from pydantic import BaseModel, Field, field_validator

class SampleRecord(BaseModel):
    """单条样本记录。"""
    id: int
    feature_1: float = Field(ge=0, le=1, description="归一化特征1")
    feature_2: float = Field(ge=0, le=1, description="归一化特征2")
    label: str
    
    @field_validator("label")
    @classmethod
    def validate_label(cls, v: str) -> str:
        valid_labels = {"positive", "negative", "neutral"}
        if v not in valid_labels:
            raise ValueError(f"无效标签: {v}, 支持: {valid_labels}")
        return v
```

**关键特性**：
- `Field(ge=0, le=1)` — 数值范围限制
- `@field_validator` — 自定义校验逻辑
- 自动生成 JSON Schema — 便于接口文档

### 3. ETL 管道设计模式

一个好的 ETL 管道应该是**可组合**和**可测试**的：

```python
from abc import ABC, abstractmethod

class PipelineStep(ABC):
    """管道步骤基类。"""
    
    @abstractmethod
    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        """处理数据并返回结果。"""
        ...

class DataPipeline:
    """数据处理管道。"""
    
    def __init__(self, steps: list[PipelineStep]) -> None:
        self.steps = steps
    
    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        result = data
        for step in self.steps:
            result = step.process(result)
        return result
```

### 4. Logging — 生产环境的眼睛

```python
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# 使用日志
logger.info("开始处理数据，共 %d 条记录", len(data))
logger.warning("发现 %d 条无效记录，已跳过", n_invalid)
logger.error("数据校验失败: %s", error_msg)
```

**日志级别**：
- `DEBUG`：开发调试信息
- `INFO`：正常流程记录
- `WARNING`：异常但可恢复的情况
- `ERROR`：失败但不影响整体的错误
- `CRITICAL`：系统级故障

---

## 📝 作业要求

### 任务：构建 CSV 数据处理管道

完成 `src/data_pipeline/` 下的代码，实现一个从 CSV 读取、清洗、验证到输出的数据管道。

#### 1. `src/data_pipeline/schema.py` — 定义数据模型

使用 Pydantic 定义以下模型：

```python
class RawRecord(BaseModel):
    """原始数据记录（CSV 中一行）。"""
    id: int
    name: str                           # 非空
    age: int = Field(ge=0, le=150)      # 0-150
    income: float = Field(ge=0)         # 非负
    category: str                       # 只能是 A/B/C

class CleanedRecord(BaseModel):
    """清洗后的数据记录。"""
    id: int
    name: str
    age: int
    income: float
    category: str
    age_group: str  # "young"(<30), "middle"(30-50), "senior"(>50)
```

#### 2. `src/data_pipeline/steps.py` — 实现管道步骤

```python
class ValidationStep(PipelineStep):
    """数据校验步骤 - 使用 Pydantic 校验每条记录。
    有效记录保留，无效记录记录到日志并丢弃。"""

class CleaningStep(PipelineStep):
    """数据清洗步骤:
    - 去除 name 字段首尾空格
    - 将 category 转为大写
    - income 保留两位小数"""

class EnrichmentStep(PipelineStep):
    """数据增强步骤:
    - 根据 age 添加 age_group 字段"""
```

#### 3. `src/data_pipeline/pipeline.py` — 组装管道

```python
class DataPipeline:
    """数据处理管道。"""
    
    def __init__(self, steps: list[PipelineStep]) -> None: ...
    def run(self, data: pd.DataFrame) -> pd.DataFrame: ...
    
def create_default_pipeline() -> DataPipeline:
    """创建默认管道: Validation → Cleaning → Enrichment"""
```

---

## ✅ 验收标准

```bash
make install  # 安装依赖
make lint     # 代码检查通过
make test     # 所有测试通过
```

---

## 🌟 扩展挑战（可选）

1. 添加 `StatisticsStep`：计算并记录数据的基本统计信息
2. 管道支持通过日志输出每步处理前后的记录数变化
3. 将管道处理结果同时输出为 CSV 和 JSON

---

## 📖 参考资源

- [Pydantic 文档](https://docs.pydantic.dev/)
- [Python logging 教程](https://docs.python.org/3/howto/logging.html)
- [ETL 设计模式](https://www.databricks.com/glossary/extract-transform-load)
