# 第 13 节：CI/CD 流水线

## 学习目标

能用自动化流水线阻止低质量代码或低质量模型进入主干和部署环境。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. GitHub Actions 工作流

CI 负责证明当前变更没有破坏质量底线。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. 模型质量门控

ML 项目的质量门控除了测试，还要包含关键模型指标。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 自动化交付检查

CD 需要明确部署条件和失败回滚策略。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：编写 CI/CD 工作流和质量门控脚本，让代码检查、测试和模型指标检查自动运行。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 流水线只跑单元测试，不检查模型指标退化。
- 把密钥和部署配置写死在仓库里。

## 本节工程要点速记

- CI 负责证明当前变更没有破坏质量底线。
- ML 项目的质量门控除了测试，还要包含关键模型指标。
- CD 需要明确部署条件和失败回滚策略。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

## 🎯 学习目标

构建 ML 项目的 CI/CD 流水线，掌握 GitHub Actions、自动化测试和模型质量门控。

---

## 📚 知识讲解

### 1. ML CI/CD vs 传统 CI/CD

**核心差异**：传统的持续集成与持续部署（CI/CD）主要针对代码变更，只要单元测试和集成测试通过即可认为系统是健康的。但在机器学习系统中，系统的行为不仅由代码决定，还由数据决定。一次看似没有 Bug 的代码提交，如果搭配了错误的模型或数据，可能导致预测效果急剧下降（Performance Bug），而这种错误传统测试无法捕捉。

因此，ML CI/CD 在测代码之外，增加了：
- **数据验证（Data Validation）**：检查用于训练和评估的数据的 Schema（约束校验，如缺失值比例、数据类型、是否有极端异常值）。
- **模型质量门控（Model Quality Gate）**：验证新训练出来的模型在关键指标上是否优于基准线或上一代模型。
- **产物管理**：每一次构建不仅打包代码容器，还要进行模型工件（Artifacts）的注册与版本绑定。

### 2. GitHub Actions 基础

**概念与原理**：GitHub Actions 是 GitHub 提供的原生 CI/CD 平台。它的核心是在代码仓库发生指定触发器事件（如 `push` 提交代码或 `pull_request` 发起合并请求）时，自动在一个干净的虚拟机环境（如 `ubuntu-latest`）中运行预定义的任务流（Workflow）。
在下方的示例中，当有代码提交时，工作流会自动：拉取代码 -> 配置 Python 环境 -> 安装依赖 -> 运行静态代码检查（Lint） -> 执行单元测试。这一系列流水线动作被称为持续集成（CI）。

```yaml
name: ML CI/CD
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: make install
      - run: make lint
      - run: make test
```

### 3. 模型质量门控

**概念与原理**：模型质量门控（Quality Gate）是 ML CI/CD 流程中决定"模型是否具备上线资格"的裁判。在自动化流水线的后期，我们可以配置一个特殊的 Job。这个 Job 会执行离线评估脚本（如 `evaluate.py`）并输出相关的精度指标（如保存在 `metrics.json` 中）。
流水线进而解析该指标，并通过条件判断：如果精度未达到设定的底线（例如代码中的 0.85），则立即抛出错误（`exit 1`），中断流水线的后续部署步骤。以此机制，能够有效拦截"劣质模型"上线，保障生产环境的安全。

```yaml
  quality-gate:
    needs: test
    steps:
      - run: python evaluate.py
      - run: |
          accuracy=$(cat metrics.json | jq '.accuracy')
          if (( $(echo "$accuracy < 0.85" | bc -l) )); then
            echo "模型精度低于阈值，阻断部署"
            exit 1
          fi
```

---

## 📖 补充阅读

### ML CI/CD 的成熟度等级

Google 定义了 MLOps 的三个成熟度等级：

| 等级 | 特征 | 自动化程度 |
|------|------|-----------|
| **Level 0** | 手动实验、手动部署 | 无 |
| **Level 1** | 自动化训练管道 | 训练自动化 |
| **Level 2** | 自动化 CI/CD + 监控 + 重训练 | 全自动化 |

今天的作业目标是达到 Level 1-2 的能力。

推荐阅读：
- [Google MLOps 成熟度模型](https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning) — 业界标准参考
- [ML Engineering at Scale](https://www.oreilly.com/library/view/reliable-machine-learning/9781098106218/) — O'Reilly 的 ML 工程书

### 测试 ML 代码的特殊挑战

ML 代码的测试和传统软件不同：
- **非确定性**：随机种子影响结果
- **数据依赖**：需要测试数据 fixture
- **性能 assertion**：精度 > 0.85 这类"模糊断言"
- **训练时间**：完整训练太慢，需要快速冒烟测试

最佳实践：
- 用小数据集 + 少 epoch 做冒烟测试
- 固定随机种子保证可复现
- 分离单元测试和集成测试
- 质量门控只做一次完整评估

推荐阅读：
- [Testing ML Systems](https://madewithml.com/courses/mlops/testing/) — Made With ML 教程
- [pytest 进阶技巧](https://docs.pytest.org/en/stable/how-to/fixtures.html) — fixture, parametrize 等

### GitOps for ML

将 Git 作为所有变更的唯一真相来源——代码、配置、模型版本的变更都通过 Git PR 触发：
- **代码变更** → CI 自动测试 → PR 合并 → 自动部署
- **模型变更** → 质量门控 → 自动注册 → 灰度发布

推荐阅读：
- [GitOps 原则](https://opengitops.dev/) — GitOps 工作组的官方定义

---

## 📖 参考资源

- [GitHub Actions 文档](https://docs.github.com/en/actions)
- [ML CI/CD 最佳实践](https://ml-ops.org/content/mlops-principles)
