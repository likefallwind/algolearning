# Day 02: 数据处理管道 🔄

![Day02 Assignment](assets/day02_assignment.png)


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

