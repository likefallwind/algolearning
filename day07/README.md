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

## 📖 参考资源

- [Optuna 文档](https://optuna.readthedocs.io/)
- [Optuna 可视化模块](https://optuna.readthedocs.io/en/stable/reference/visualization/)
