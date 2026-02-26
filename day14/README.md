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

## 📖 参考资源

- [A/B Testing 统计学基础](https://www.evanmiller.org/ab-testing/)
- [scipy.stats 文档](https://docs.scipy.org/doc/scipy/reference/stats.html)
