# 第 4 节项目：实验追踪与配置管理

## 你将学到什么

通过这个项目，你将亲手体验 Hydra 配置分层、MLflow 实验追踪、可复现训练记录 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

搭建实验管理系统，用配置文件驱动训练参数，并记录指标、参数和产物。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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

### 任务：搭建实验管理系统

#### 1. `config/config.yaml` — 配置文件
定义模型、数据、训练的配置结构。

#### 2. `src/experiment/config.py` — 配置加载
```python
class ExperimentConfig:
    """实验配置包装类。支持从 YAML 加载和命令行覆盖。"""
```

#### 3. `src/experiment/tracker.py` — 实验追踪器
```python
class ExperimentTracker:
    """封装 MLflow 的实验追踪器。"""
    def start_run(self, run_name: str) -> None: ...
    def log_params(self, params: dict) -> None: ...
    def log_metrics(self, metrics: dict, step: int | None = None) -> None: ...
    def log_artifact(self, filepath: str) -> None: ...
    def end_run(self) -> None: ...
```

#### 4. `src/experiment/runner.py` — 实验运行器
```python
class ExperimentRunner:
    """整合配置+追踪的实验运行器。"""
    def run(self) -> dict[str, float]:
        """加载配置 → 设置种子 → 加载数据 → 训练 → 评估 → 记录"""
```

#### 5. 额外: 运行实验后用 mlflow ui 查看结果

---

## ✅ 验收标准

```bash
make install && make lint && make test

```
