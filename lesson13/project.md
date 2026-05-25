# 第 13 节项目：CI/CD 流水线

## 你将学到什么

通过这个项目，你将亲手体验 GitHub Actions 工作流、模型质量门控、自动化交付检查 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

编写 CI/CD 工作流和质量门控脚本，让代码检查、测试和模型指标检查自动运行。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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

### 场景说明

代码写好了、测试通过了、Docker 也配好了，但每次部署还要手动操作？今天你将构建 ML 项目的 CI/CD 流水线，使用 **GitHub Actions** 实现自动化测试和模型质量门控。代码推送后自动运行 lint + test，模型精度低于阈值则阻断部署。

---

### 任务 1：`.github/workflows/ci.yml` — CI 流水线

编写 GitHub Actions 工作流，在每次 push 和 PR 时自动运行检查：

```yaml
name: ML CI
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: make install    # 安装依赖
      - run: make lint       # 代码检查
      - run: make test       # 运行测试
```

> 💡 **GitHub Actions 关键概念**：
>
> | 概念 | 说明 |
> |------|------|
> | `on` | 触发条件（push、pull_request、schedule 等） |
> | `jobs` | 一组并行运行的任务 |
> | `steps` | 任务中顺序执行的步骤 |
> | `uses` | 引用预构建的 Action |
> | `run` | 执行 shell 命令 |

---

### 任务 2：`.github/workflows/cd.yml` — CD 流水线

在 CI 通过后，执行质量门控和部署：

```yaml
name: ML CD
on:
  push:
    branches: [main]   # 仅 main 分支触发

jobs:
  deploy:
    needs: test        # 依赖 CI 通过
    steps:
      - run: python scripts/evaluate_gate.py --threshold 0.85
      - run: echo "部署到生产环境..."
```

---

### 任务 3：`scripts/evaluate_gate.py` — 质量门控脚本

实现 `evaluate_model` 函数，训练模型并检查精度是否达到阈值：

```python
def evaluate_model(threshold: float = 0.85) -> dict[str, object]:
    """训练模型并评估是否达到质量门控标准。

    Returns: {"accuracy": float, "passed": bool}
    """
```

> 💡 **实现步骤**：
> 1. 加载数据：`X, y = load_iris(return_X_y=True)`
> 2. 训练模型：`model = RandomForestClassifier(n_estimators=100)`
> 3. 交叉验证：`scores = cross_val_score(model, X, y, cv=5)`
> 4. 计算平均精度：`accuracy = scores.mean()`
> 5. 判断是否通过：`passed = accuracy >= threshold`
> 6. 可选：将结果写入 `metrics.json` 文件

**验收**：
- `evaluate_model(threshold=0.70)` 应通过（Iris 数据集上 RF 精度远超 70%）
- `evaluate_model(threshold=0.999)` 应失败（几乎不可能达到 99.9%）
- 返回字典应包含 `"accuracy"` 和 `"passed"` 键

---

### 任务 4：`Makefile` — 封装 CI 各步骤

确保 Makefile 中包含以下 target：

| Target | 命令 |
|--------|------|
| `install` | `pip install -e ".[dev]"` |
| `lint` | `ruff check src/ test/` + `mypy src/` |
| `test` | `pytest test/ -v` |
| `quality-gate` | `python scripts/evaluate_gate.py` |

---

## ✅ 最终验收

```bash
make lint && make test && make quality-gate
# GitHub Actions 流水线在 Push 后自动运行
```

---

## 🌟 扩展挑战（可选）

1. 添加代码覆盖率检查（`pytest --cov`），覆盖率低于 80% 则阻断
2. 实现模型版本自动注册：CI 通过后自动将模型注册到 ModelRegistry
3. 添加 Slack/邮件通知：CI 失败时自动通知团队
