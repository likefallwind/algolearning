# 第 2 节：数据处理管道

## 学习目标

能把数据加载、校验、清洗和转换拆成可测试的工程模块。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. Pydantic 数据契约

数据契约先定义字段、类型和业务约束，再让代码围绕契约运行。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. ETL 管道分层

ETL 每一步只做一类事情，方便测试和替换。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 日志与异常处理

日志要记录管道状态和异常上下文，不能只依赖 `print`。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：构建一个可验证、可追踪的 CSV 数据处理管道，将原始记录转换为稳定的训练数据输入。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 在转换函数里混合读取文件、清洗、统计和保存。
- 校验失败时静默丢弃数据，导致后续模型问题难以追踪。

## 本节工程要点速记

- 数据契约先定义字段、类型和业务约束，再让代码围绕契约运行。
- ETL 每一步只做一类事情，方便测试和替换。
- 日志要记录管道状态和异常上下文，不能只依赖 `print`。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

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

**Pydantic 是什么？**
Pydantic 是当前 Python 生态中最流行的数据验证和设置管理库。它基于 Python 的类型注解（Type Hints）机制，通过定义专门的模型类，在代码运行时（Runtime）确保传入的数据符合预期的结构和类型。

**相比直接规定变量类型（类型注解）的差别是什么？**
- **静态提示 vs 运行时强校验**：Python 原生的类型注解（如 `age: int`）仅仅是语法层面的“提示”，用作 IDE 智能补全或配合 mypy 这种静态扫描工具在运行前找 Bug。如果在代码实际运行期间传入了 `"18"`（字符串形态），原生 Python 底层并不会报错拦截。而 Pydantic 会在**运行时**强制接管并校验数据，一旦类型错误或者约束不满足，立刻引发 `ValidationError` 并退出，在系统边界实施 Fail Fast。
- **自动解析与转换（Parsing / Coercion）**：Pydantic 的核心理念不仅仅是验证，更是转换并解析。如果模型声明了一个 `int` 字段，而传入了具有兼容性的数据比如 `"18"`，Pydantic 不需要你手动做强制类型转换，而是会自动地将它转成 `18` 这个整数型。
- **丰富的业务规则约束**：纯靠原生类型无法直接表达“取值范围在 0 到 1 之间的小数”或“必须出现在给定白名单内”。在 Pydantic 里，我们可以通过 `Field` 和 `@field_validator` 装饰器，直观地内嵌自定义规则，大量削减了手动写 `if ... raise ...` 的样板式防御代码。

Pydantic 的基础使用如下，自动做类型转换和强校验：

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

**什么是 ETL？**
ETL 代表 **E**xtract（提取）、**T**ransform（转换）和 **L**oad（加载），这是数据工程和数据科学流水线中最经典的架构模式之一：
- **Extract**：从多源系统（如原始的 CSV 文件、数据库、第三方 API）中读取待处理数据。
- **Transform**：在中间层进行大量的主力工作，包括数据清洗、缺失值处理、特征计算、数据验证和结构转换。
- **Load**：把最终清洗和规范化好的数据写入最终目的地（如已清洗的特征表、数据仓库），供分析和机器学习模型训练使用。

**如何在代码中体现可组合与可测试？**
把所有转换逻辑堆叠在一个庞大的脚本或甚至上千行的复杂函数里，是造成数据代码腐化的常见原因。下面的面向对象设计模式展示了一个好的 ETL 管道应该具备的特性：

1. **可组合（Composability）体现：**
   在示例中，每一种清洗或处理操作都被抽象为一个继承于 `PipelineStep` 的独立类。这些 Step 具有统一的标准化接口：接收并返回一个 `pd.DataFrame`（这是 Pipeline 设计理念里的“管道接口一致性”）。
   这使得它们像乐高积木一样，负责编排的 `DataPipeline` 类可以通过一个简单的 for 循环，将任何数量、任何排列顺序的 Step 顺畅串联起来。随着业务增长加入一项新的数据脱敏规则时，开发人员只需新建一个实现了 `.process()` 方法的类并挂载进流程列表，而对已有主干逻辑和其他步骤做到“零修改”，这吻合“开闭原则（OCP）”。

2. **可测试（Testability）体现：**
   在单例的巨大函数中测试某一个特定的异常边缘条件是极其痛苦的，你需要从头初始化环境并拼凑出能走到那行逻辑的全环境数据。
   但在这种基于解耦 Step 的设计下，测试极为轻量。为了测试某个刚写好的 Step（如"处理非法年龄Step"），我们可以只单独实例化这个特定的 Step 类，手工用字典或是很简单的代码生成一个只有几行 mock 数据的微型 `pd.DataFrame`（其中包含正常行和特意设计的含异常字段行）作为输入，然后简单断言其输出是否把异常给处理到了预期状态。这类细粒度测试写起来飞快且覆盖率极高，不需要依赖前置甚至整个工程的数据流。

实现以上特性的典型代码结构如下：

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

## 📖 补充阅读

### 数据契约（Data Contracts）

Pydantic 做的事情本质上是**数据契约**——在数据生产者和消费者之间建立明确的约定。在大型团队中，数据契约通常包括：
- **Schema 定义**：字段名、类型、约束
- **语义说明**：每个字段的业务含义
- **SLA**：数据更新频率、延迟保证

Pydantic v2 相比 v1 有巨大性能提升（核心用 Rust 重写），且 API 有显著变化（如 `@validator` → `@field_validator`）。

推荐阅读：
- [Pydantic v1 vs v2 迁移指南](https://docs.pydantic.dev/latest/migration/) — 了解 v2 的改动
- [Data Contracts 概念](https://datacontract.com/) — 数据契约在企业中的应用
- [Pandera](https://pandera.readthedocs.io/) — 另一个 DataFrame 验证框架，适合 pandas 场景

### 日志 vs Print

初学者常用 `print()` 调试，但生产环境必须用 `logging`：

| 特性 | print | logging |
|------|-------|---------|
| 级别控制 | ❌ | ✅ DEBUG/INFO/WARNING/ERROR |
| 输出位置 | 只能 stdout | 文件/控制台/远端都行 |
| 格式化 | 手动 | 自动加时间戳、模块名 |
| 生产可用 | ❌ | ✅ |

推荐阅读：
- [Python Logging Cookbook](https://docs.python.org/3/howto/logging-cookbook.html) — 高级日志用法
- [structlog](https://www.structlog.org/) — 结构化日志库，适合 JSON 格式输出

### 防御式编程

今天作业中大量使用的**数据验证 + 异常抛出**模式就是防御式编程的核心思想——**不要信任任何外部输入**。在 ML 管道中尤其重要，因为数据质量直接影响模型质量。

推荐阅读：
- [Clean Code（代码整洁之道）](https://book.douban.com/subject/4199741/) — 第 7 章专门讲错误处理

---

## 📖 参考资源

- [Pydantic 文档](https://docs.pydantic.dev/)
- [Python logging 教程](https://docs.python.org/3/howto/logging.html)
- [ETL 设计模式](https://www.databricks.com/glossary/extract-transform-load)
