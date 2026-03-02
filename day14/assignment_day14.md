# Day 14: A/B Testing 与灰度发布 🔀

![Day14 Assignment](assets/day14_assignment.png)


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
