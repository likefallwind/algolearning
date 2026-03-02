# Day 13: CI/CD 流水线 🔄

![Day13 Assignment](assets/day13_assignment.png)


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
| `lint` | `ruff check src/ tests/` + `mypy src/` |
| `test` | `pytest tests/ -v` |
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
