# Day 07: 超参数优化 🎯

## 🎯 学习目标

掌握使用 **Optuna** 进行自动化超参数搜索，理解贝叶斯优化原理和剪枝策略。

---

## 📚 知识讲解

### 1. 超参搜索方法对比

| 方法 | 原理 | 效率 | 实现复杂度 |
|------|------|------|-----------|
| 网格搜索 | 穷举所有组合 | ❌ 低 | ⭐ 简单 |
| 随机搜索 | 随机采样 | ⚠️ 中 | ⭐ 简单 |
| 贝叶斯优化 | 基于历史结果建模 | ✅ 高 | ⭐⭐ 中等 |

### 2. Optuna 核心概念

```python
import optuna

def objective(trial: optuna.Trial) -> float:
    # 定义搜索空间
    n_estimators = trial.suggest_int("n_estimators", 50, 500)
    max_depth = trial.suggest_int("max_depth", 3, 15)
    learning_rate = trial.suggest_float("learning_rate", 1e-4, 1e-1, log=True)
    
    model = GradientBoosting(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=learning_rate,
    )
    score = cross_val_score(model, X, y, cv=5).mean()
    return score

study = optuna.create_study(direction="maximize")
study.optimize(objective, n_trials=100)
```

### 3. 剪枝策略

Optuna 可以在中间结果不佳时提前终止试验：

```python
study = optuna.create_study(
    direction="maximize",
    pruner=optuna.pruners.MedianPruner(n_startup_trials=5),
)
```

---

## 📝 作业要求

#### 1. `src/hpo/search_space.py` — 搜索空间定义
定义不同模型的超参搜索空间。

#### 2. `src/hpo/optimizer.py` — 优化器
集成 Optuna，实现超参优化流程和结果可视化。

#### 3. `src/hpo/config_writer.py` — 配置生成
将最佳超参自动写入 YAML 配置文件。

---

## ✅ 验收标准

```bash
make install && make lint && make test
```
---

## 📖 补充阅读

### 贝叶斯优化的直觉

贝叶斯优化的核心思想：**用历史实验结果来预测下一次应该尝试什么参数**。

传统网格搜索盲目遍历，而贝叶斯优化会：
1. 建立一个**代理模型**（Surrogate Model），预测每组参数的可能分数
2. 用**采集函数**（Acquisition Function）决定下次尝试哪组参数
3. 在"看起来好"和"不确定"之间**权衡探索和利用**

Optuna 使用的是 TPE（Tree-structured Parzen Estimator）算法，不需要理解其数学细节，只需知道：它比随机搜索聪明，但比网格搜索快很多。

推荐阅读：
- [贝叶斯优化入门（图解）](https://distill.pub/2020/bayesian-optimization/) — 最直观的可视化解释
- [TPE 算法论文](https://papers.nips.cc/paper/2011/hash/86e8f7ab32cfd12577bc2619bc635690-Abstract.html) — Optuna 底层算法

### 大规模超参优化

当搜索空间很大、单次训练很慢时，需要更高效的策略：
- **剪枝**：早期淘汰表现差的试验（今天作业已涉及）
- **并行化**：多 worker 同时搜索不同参数
- **迁移学习**：利用历史实验结果加速新任务搜索
- **多目标优化**：同时优化精度和推理速度

推荐阅读：
- [Optuna 分布式优化](https://optuna.readthedocs.io/en/stable/tutorial/10_key_features/004_distributed.html) — 多进程加速
- [Ray Tune](https://docs.ray.io/en/latest/tune/) — 大规模并行超参搜索框架

### AutoML 生态

超参优化是 AutoML 的子集。完整的 AutoML 还包括自动特征选择、模型选择、架构搜索：
- **Auto-sklearn**：基于 sklearn 的 AutoML
- **FLAML**：微软的轻量级 AutoML
- **AutoGluon**：亚马逊的 AutoML 框架

推荐阅读：
- [AutoML.org](https://www.automl.org/) — AutoML 研究社区
- [FLAML 文档](https://microsoft.github.io/FLAML/) — 微软出品，又快又好

---

## 📖 参考资源

- [Optuna 文档](https://optuna.readthedocs.io/)
- [Optuna 可视化模块](https://optuna.readthedocs.io/en/stable/reference/visualization/)
