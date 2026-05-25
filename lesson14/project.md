# 第 14 节项目：A/B Testing 与灰度发布

## 你将学到什么

通过这个项目，你将亲手体验 流量路由、统计显著性检验、灰度发布与 Feature Flag 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

实现 A/B 测试路由器、指标收集和统计分析器，支持多版本模型在线对比。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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

新模型离线评估效果更好，但真的比旧模型好吗？你需要通过 **A/B Testing** 来验证。今天你将实现流量路由器（按权重分配请求到不同模型）、指标收集器（记录每个版本的预测结果）和统计分析器（卡方检验判断差异是否显著）。

---

### 任务 1：`src/ab_testing/router.py` — 流量路由器

实现 `TrafficRouter` 类，基于权重将请求分配到不同模型版本：

```python
class TrafficRouter:
    def __init__(self, models: dict[str, Any], weights: dict[str, float]) -> None:
        # models: {"v1": model_a, "v2": model_b}
        # weights: {"v1": 0.8, "v2": 0.2}（权重之和应为 1.0）

    def route(self, request_id: str | None = None) -> tuple[str, Any]:
        """根据权重随机选择模型，返回 (模型名, 模型对象)。"""

    def update_weights(self, weights: dict[str, float]) -> None:
        """运行时动态更新流量权重。"""
```

> 💡 **提示**：使用 `random.choices` 按权重随机选择：
> ```python
> import random
> model_name = random.choices(
>     list(self.weights.keys()),
>     weights=list(self.weights.values()),
> )[0]
> return model_name, self.models[model_name]
> ```

**验收**：
- 权重 `{"v1": 0.8, "v2": 0.2}` 分配 1000 次请求，v1 的比例应在 70%-90% 之间
- `update_weights` 更新后路由行为应立即改变

---

### 任务 2：`src/ab_testing/router.py` — 指标收集器

实现 `ABCollector` 类，收集每个模型版本的预测结果和延迟：

```python
class ABCollector:
    def __init__(self) -> None:
        # 初始化存储结构（如 defaultdict）

    def record(self, model_name: str, prediction: int,
               actual: int | None = None, latency: float = 0.0) -> None:
        """记录一次预测结果。"""

    def get_summary(self) -> dict[str, dict[str, float]]:
        """返回各版本的汇总统计。
        格式: {"v1": {"total": 100, "accuracy": 0.95, "avg_latency": 0.01}, ...}
        """
```

> 💡 **提示**：
> - 使用 `list` 或 `defaultdict(list)` 存储每个模型版本的记录
> - `get_summary` 中计算 `total`（记录数）、`accuracy`（prediction == actual 的比例）、`avg_latency`（平均延迟）

**验收**：记录 3 条数据后，`get_summary()` 返回的字典包含对应的模型名，且 `total` 计数正确。

---

### 任务 3：`src/ab_testing/router.py` — 统计分析器

实现 `SignificanceAnalyzer` 类，使用卡方检验判断两组结果的差异是否具有统计显著性：

```python
class SignificanceAnalyzer:
    @staticmethod
    def is_significant(
        control_successes: int, control_total: int,
        treatment_successes: int, treatment_total: int,
        alpha: float = 0.05,
    ) -> dict[str, object]:
        """卡方检验。
        Returns: {"is_significant": bool, "p_value": float, "alpha": float}
        """
```

> 💡 **提示**：使用 `scipy.stats.chi2_contingency` 进行卡方检验：
> ```python
> from scipy.stats import chi2_contingency
>
> table = [
>     [control_successes, control_total - control_successes],
>     [treatment_successes, treatment_total - treatment_successes],
> ]
> _, p_value, _, _ = chi2_contingency(table)
> return {"is_significant": p_value < alpha, "p_value": p_value, "alpha": alpha}
> ```

**验收**：
- 600/1000 vs 700/1000 → 差异显著（`is_significant = True`）
- 500/1000 vs 505/1000 → 差异不显著（`is_significant = False`）

---

## ✅ 最终验收

```bash
make install && make lint && make test
```

---

## 🌟 扩展挑战（可选）

1. 实现基于用户 ID 的确定性路由（同一用户始终看到同一版本）
2. 实现 Multi-Armed Bandit（Epsilon-Greedy）策略，边测试边优化
3. 添加样本量计算功能：给定期望最小可检测效果，计算需要多少样本
