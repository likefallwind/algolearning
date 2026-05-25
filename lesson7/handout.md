# 第 7 节：超参数优化

## 学习目标

能把超参搜索从手工试错升级为可复现、可扩展的优化流程。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. 搜索空间设计

搜索空间表达了你允许优化器探索的模型假设范围。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. Optuna Study 与 Objective

Objective 函数必须稳定返回可比较的目标值。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 剪枝与最优配置导出

剪枝用于尽早停止明显表现差的 trial，节省算力。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：封装超参数优化器，定义搜索空间、运行多轮 trial，并输出最佳参数配置。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 搜索空间过宽导致试验预算被浪费。
- Objective 内部包含随机性但没有固定种子。

## 本节工程要点速记

- 搜索空间表达了你允许优化器探索的模型假设范围。
- Objective 函数必须稳定返回可比较的目标值。
- 剪枝用于尽早停止明显表现差的 trial，节省算力。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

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

### 2. 为什么选择 Optuna？（工业界主流选择）

在超参数优化（HPO）领域，**Optuna 是目前工业界使用最广泛、最主流的新一代调参框架之一**。相比其他工具，它有以下核心优势：

1. **降维打击传统搜索（网格/随机）：**
   - sklearn 自带的网格搜索是穷举，随机搜索是碰运气。
   - Optuna 默认采用基于贝叶斯优化的 **TPE (Tree-structured Parzen Estimator)** 算法，能够“吸取历史教训”，根据过往结果预测最佳方向，极大减少寻找最优解的试验次数。
2. **超越老牌王者 Hyperopt 的优秀 API 设计：**
   - 早期的主流框架 Hyperopt 采用 `Define-and-Run`（静态定义），需预先用复杂的嵌套字典定义整个搜索空间，代码编写极度“反人类”。
   - Optuna 采用 **`Define-by-Run`（动态定义）** 设计，直接在目标函数中动态声明参数范围。这可以直接结合普通的 `if-else` 分支逻辑去构建复杂的搜索空间，极其符合程序员直觉。
3. **一等公民的提前终止（Pruning / 剪枝）机制：**
   - 在训练过程中，若 Optuna 发现当前组超参数在初期的表现很明显很差，它会**提前终止（剪枝）**本次试验，避免浪费算力把它强行训练完，从而为您省下大量时间去试其他参数。
4. **与其他现代框架（如 Ray Tune）的对比：**
   - **Ray Tune** 是为超大规模分布式集群（如大厂里成百上千张显卡并跑）设计的，调度能力强。
   - **Optuna** 胜在轻量、开箱即用。它自带一套完备的可视化分析模块，支持基于 sqlite 数据库断点续传（训练中断不怕丢结果），并且能极简地支持单机和常规多节点并发。即便是 Ray Tune 内部，也经常套用 Optuna 的搜索算法来找参数组合。对于绝大部分算法工程师日常任务，Optuna 的综合性价比最优。

### 3. Optuna 核心概念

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

### 4. 剪枝策略

Optuna 可以在中间结果不佳时提前终止试验：

```python
study = optuna.create_study(
    direction="maximize",
    pruner=optuna.pruners.MedianPruner(n_startup_trials=5),
)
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
