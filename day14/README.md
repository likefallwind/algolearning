# Day 14: A/B Testing 与灰度发布 🔀

## 🎯 学习目标

实现模型 A/B Testing 框架，掌握流量分配、统计显著性检验和灰度发布策略。

---

## 📚 知识讲解

### 1. 为什么需要 A/B Testing？

即使新模型在离线评估中表现更好，也不代表它在线上一定更好：
- 离线数据集可能有偏差
- 用户行为是动态变化的
- 系统层面的延迟差异也会影响效果

### 2. 流量路由器

```python
import random

class TrafficRouter:
    """基于权重的流量路由器。"""
    
    def __init__(self, models: dict[str, Any], weights: dict[str, float]):
        self.models = models
        self.weights = weights
    
    def route(self, request) -> tuple[str, Any]:
        """根据权重随机选择模型。"""
        model_name = random.choices(
            list(self.weights.keys()),
            weights=list(self.weights.values()),
        )[0]
        return model_name, self.models[model_name]
```

### 3. 统计显著性检验

```python
from scipy.stats import chi2_contingency

def is_significant(
    control_successes, control_total,
    treatment_successes, treatment_total,
    alpha=0.05,
) -> bool:
    """卡方检验判断两组的差异是否显著。"""
    table = [
        [control_successes, control_total - control_successes],
        [treatment_successes, treatment_total - treatment_successes],
    ]
    _, p_value, _, _ = chi2_contingency(table)
    return p_value < alpha
```

---

## 📝 作业要求

#### 1. `src/ab_testing/router.py` — 流量路由器
#### 2. `src/ab_testing/collector.py` — 指标收集器
#### 3. `src/ab_testing/analyzer.py` — 统计分析器
#### 4. 测试验证流量分配均匀性和统计检验正确性

---

## ✅ 验收标准

```bash
make install && make lint && make test
```
---

## 📖 补充阅读

### A/B Testing 的常见陷阱

A/B 测试看似简单，实际暗藏陷阱：
- **Peeking Problem**：还没到统计显著就提前看结果并做决策
- **Multiple Testing**：同时测太多指标，增加假阳性
- **Network Effect**：用户之间互相影响（如社交网络）
- **Novelty Effect**：新功能因为"新鲜感"获得更多点击
- **样本量不足**：效果小时需要更大的样本量

推荐阅读：
- [Evan Miller: A/B Testing 常见错误](https://www.evanmiller.org/how-not-to-run-an-ab-test.html) — 经典文章
- [A/B Testing 样本量计算器](https://www.evanmiller.org/ab-testing/sample-size.html) — 确定需要多少样本

### 多臂老虎机（Multi-Armed Bandit）

传统 A/B Testing 需要等测试结束才能得出结论。MAB 算法可以**边测试边优化**：
- **Epsilon-Greedy**：大部分流量给当前最优，少量探索
- **Thompson Sampling**：基于贝叶斯后验概率采样
- **UCB（Upper Confidence Bound）**：选择置信上界最大的

MAB 特别适合需要快速迭代的场景（如推荐系统）。

推荐阅读：
- [Bandit Algorithms 入门](https://lilianweng.github.io/posts/2018-01-23-multi-armed-bandit/) — Lilian Weng 的博客
- [Google 的 Bayesian A/B Testing](https://www.dynamicyield.com/lesson/bayesian-testing/) — 贝叶斯方法 vs 频率方法

### Feature Flags

A/B Testing 的基础设施是 Feature Flag（功能开关）——通过配置控制某个功能对哪些用户可见：

```python
if feature_flags.is_enabled("new_model_v2", user_id=user.id):
    prediction = model_v2.predict(features)
else:
    prediction = model_v1.predict(features)
```

主流 Feature Flag 工具：LaunchDarkly, Unleash, Flagsmith

推荐阅读：
- [Feature Flags 最佳实践](https://martinfowler.com/articles/feature-toggles.html) — Martin Fowler 的经典文章

---

## 📖 参考资源

- [A/B Testing 统计学基础](https://www.evanmiller.org/ab-testing/)
- [scipy.stats 文档](https://docs.scipy.org/doc/scipy/reference/stats.html)
