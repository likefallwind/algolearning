# Day 14: A/B Testing 与灰度发布 🔀

![Day14 Handout](assets/day14_handout.png)


## 🎯 学习目标

实现模型 A/B Testing 框架，掌握流量分配、统计显著性检验和灰度发布策略。

---

## 📚 知识讲解

### 1. 为什么需要 A/B Testing？

**核心动机**：在算法迭代过程中，**离线评估指标（如 AUC、F1-score）往往不能完全等价于线上商业指标（如点击率、转化率、留存率、收入）**。一个在离线测试集上提升明显的模型，部署到线上后可能因为以下原因导致业务效果下降：
- **离线数据集偏差**：过去的静态测试数据无法覆盖当下的真实用户分布。
- **用户行为动态变化**：用户对新模型的推荐结果产生了截然不同的互动方式。
- **系统延迟影响**：如果新模型虽然更准但计算延迟高了 100 毫秒，可能导致用户不耐烦流失，最终总收益反而下降。

因此，A/B Testing 是通过将真实的线上流量一分为二（对照组 Control 和实验组 Treatment），控制其他单一变量不变，使用真实用户的反馈来严格评估新模型价值的黄金准则。

### 2. 流量路由器

**概念与原理**：在微服务架构中，实现 A/B Testing 的第一步是拦截来自网关的请求，并根据预设规则将请求分发给不同的模型服务。这就是流量路由器（Traffic Router）的作用。在最简单的灰度发布中，可以通过基于权重的随机划分将一定比例（如 5%）的流量引入新模型。
*注意*：在真实的严谨 A/B 实验中，单纯的 `random.choices` 并不够用，因为需要保证**用户纯度**——同一个用户在实验期间必须被稳定地路由到同一个组，否则用户的体验会割裂，实验数据也会被污染。这通常通过对 User ID 结合实验盐值进行哈希取模来实现。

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

**概念与原理**：收集到 A 和 B 两组的业务指标反馈后，我们不能简单地因为 "B 组点击率 5.2% > A 组 5.0%" 就断定新模型更好。因为在有限的样本下，这种差异有可能是仅仅由随机涨落（运气导致的抽样误差）造成的。
统计显著性检验用于量化这种随机概率，它回答的问题是："如果 A 和 B 实际上没有区别，我们观察到当前或更极端差异的概率（P-value）是多少？"。
在下面的代码中，我们使用了卡方检验（Chi-Square Test），常用于对比两个分类变量（如成功/失败比例）的差异。当得到的 P-value 小于常规门槛（如 0.05）时，我们才能有底气地说：新模型的提升是统计上显著的，可以全面推全上线。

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

