# 第 2 节项目：数据处理管道

## 你将学到什么

通过这个项目，你将亲手体验 Pydantic 数据契约、ETL 管道分层、日志与异常处理 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

构建一个可验证、可追踪的 CSV 数据处理管道，将原始记录转换为稳定的训练数据输入。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

## 任务分解

### Task 1：阅读脚手架和测试
**目标：** 找出 `src/`、配置文件和 `test/` 中已经给出的接口与行为约束。
**提示：** 先运行一次测试，记录失败信息，再回到代码中定位 TODO 或缺失逻辑。

### Task 2：实现核心工程逻辑
**目标：** 围绕本节核心知识点补全项目代码或配置。
**提示：** 每次只实现一个小行为，并用最相关的测试验证。

### Task 3：完善质量检查
**目标：** 让本节项目通过格式、静态检查和单元测试。
**提示：** 优先使用 `make lint`、`make test` 或项目文档中的验收命令。

### Task 4：对照参考实现复盘
**目标：** 完成后再阅读 `answer/`，比较你的实现与参考实现的接口、边界处理和测试覆盖。
**提示：** 重点看设计差异，不要只看代码行数是否一致。

## 参考实现

完整参考实现放在本节 `answer/` 目录。建议先独立完成，再打开参考实现对照。

## 验收标准

- [ ] 能在本节目录内完成依赖安装或环境准备。
- [ ] 能通过本节 `project.md` 下方原始任务中的核心验收命令。
- [ ] 能说明本节 2-3 个核心知识点分别落在哪些代码或配置中。
- [ ] 能根据测试失败信息定位并修复问题。

## 挑战任务（选做）

- 为关键函数补充更严格的边界测试。
- 为项目增加一条真实工程中常见的错误输入，并给出清晰错误信息。
- 用 README 或注释记录一次你认为重要的工程取舍。

## 原项目任务说明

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
