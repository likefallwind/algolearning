# 第 5 节：训练流水线构建

## 学习目标

能把训练循环重构为可扩展、可测试、可插拔的工程组件。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. Trainer 抽象

Trainer 管主流程，Callback 管可插拔副作用。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. Callback 回调机制

Checkpoint 不只保存模型，也应考虑配置、指标和训练状态。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. Checkpoint 与训练状态

训练框架的关键是稳定接口，而不是一次性脚本。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：实现一个训练器和回调系统，把训练主流程、日志、评估和检查点保存解耦。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 把日志、评估、保存模型全部写进训练循环内部。
- 只保存模型权重，无法知道它来自哪次实验。

## 本节工程要点速记

- Trainer 管主流程，Callback 管可插拔副作用。
- Checkpoint 不只保存模型，也应考虑配置、指标和训练状态。
- 训练框架的关键是稳定接口，而不是一次性脚本。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

## 🎯 学习目标

构建**模块化训练流水线**，实现训练循环抽象、回调机制、Checkpoint 管理和早停策略。

---

## 📚 知识讲解

### 1. 为什么需要训练流水线？

实验代码中的训练循环往往是"一次性"代码。生产级训练需要：
- **中断恢复**：训练到一半断电，能从 checkpoint 继续
- **早停**：验证集指标不再提升，自动停止
- **回调**：训练过程中灵活插入自定义逻辑
- **日志**：实时记录 loss 和 metrics

### 2. Trainer 抽象

Trainer 是深度学习与机器学习工程中一种经典且极其普遍的**设计模式（Design Pattern）**。在传统的模型训练中，开发者往往需要手写冗长的 `for` 循环，包含前向传播、计算损失、反向传播、参数更新等繁杂且每次都一样的逻辑，这样的代码极难复用与维护。

Trainer 的核心思想在于：**将模型训练中“固定不变”的流程封装起来，将“可变”的辅助逻辑通过插件（Callbacks）暴露出去。** 它就像是一个工厂的主控台，你只需传入数据、模型和优化器，挂载需要的插件，调用 `fit` 即可自动完成标准流水的训练全过程。

```python
class Trainer:
    def __init__(self, model, optimizer, callbacks=None):
        self.model = model
        self.callbacks = callbacks or []

    def fit(self, train_data, val_data, epochs):
        for epoch in range(epochs):
            self._run_callbacks("on_epoch_start", epoch)
            train_loss = self._train_epoch(train_data)
            val_metrics = self._evaluate(val_data)
            self._run_callbacks("on_epoch_end", epoch, train_loss, val_metrics)
            if self._should_stop:
                break
```

> **💡 思考：这套代码是自己手写好，还是用现成的库好？**
>
> - **工业级现成框架（强烈推荐在工作中使用）：**
>   对于真实的工程项目，**不要“重复造轮子”**。当今生态提供了极其成熟的抽象（如基于 PyTorch 领域的 `PyTorch Lightning`、自然语言处理标准的 `Hugging Face Transformers` 内置 Trainer 等）。它们能极大精简代码量，且默认支持多机多卡分布式训练、混合精度训练、日志实验追踪等强大底层优化。
> - **自行手写实现（教学与灵活定制场景）：**
>   在教学阶段，自己动手写数十行微型的 Trainer 对于真正搞懂 `on_epoch_start` -> `forward` -> `backward` -> `on_epoch_end` 等生命周期执行逻辑至关重要，只有这样在遇到诸如 Loss 不降或内存泄漏的 bug 时才知道去哪里排查，避免沦为了纯粹的“调包侠”。此外，少数前沿或复杂的特殊训练场景可能也会由于框架太死板而需要研究人员去自主重头构造高度定制化的 Trainer 系统。

### 3. 回调系统设计

**回调系统（Callback System）**是一种非常经典的软件设计模式。通俗地说，它就像是给主训练循环安装了各种能被触发响应的“外接传感器/插件”。其核心目的在于**代码解耦（Decoupling）**：让训练器的主逻辑不必硬编码满天飞的各类“通知、模型存盘及提早退出”逻辑，只需专注于纯粹的前后向传播更新参数过程。

```python
class Callback(ABC):
    def on_epoch_start(self, epoch: int) -> None: ...
    def on_epoch_end(self, epoch: int, train_loss: float, val_metrics: dict) -> None: ...
    def on_train_end(self) -> None: ...

class EarlyStopping(Callback):
    """验证指标连续 patience 轮不提升则停止。"""

class ModelCheckpoint(Callback):
    """每轮保存最佳模型到磁盘。"""
```

> **💡 深入理解 Callback**
>
> **1. 为什么 `Callback` 需要继承自 `ABC`？**
> 代码中的 `Callback` 继承自 Python 内置的 `ABC`（即 Abstract Base Class，抽象基类），这么做有三大好处：
> - **规定接口契约**：明确指定了未来所有派生插件都“能”具备哪些内置生命周期（Hooks/钩子）的方法。
> - **提供默认空实现**：基类里的空逻辑方法，使得开发者编写一个新插件时只需去重写其**真正关心的节点**。例如只需要记录耗时的插件可仅重载 `on_epoch_end`，其它未重写的方法会自动调用父类原本的“什么也不干”的代码，不会抛出异常。
> - **限制实例化**：从代码层面明确要求基类只是一个起约束作用的模板，不能随便去创建那些无具体意义的默认 `Callback` 基类对象。
>
> **2. Callback 与 Trainer 是怎么具体配合协同的？**
> 它们通过**事件驱动**（Hooks 机制）完美配合：
> - **注册（挂载）**：提前把各个编写好的插件（如 `EarlyStopping` 等）放在一个列表里，在 Trainer 初始化时交给 `self.callbacks` 保存。
> - **触发（广播）**：随着 `Trainer.fit` 不停循环迭代，控制流走到某个特殊节点（例如 epoch 的末端计算完了当前的 `train_loss` 时），Trainer 会统一通知 `self._run_callbacks("on_epoch_end", epoch... )`，把状态和数据无差别的释放出来。
> - **被动响应与干预（反作用）**：各个插件对象收到相关数据后开始触发对应实现的方法。如果满足极值条件（比如达到了早停阈值），某些插件甚至可以靠直接或间接地修改它绑定的 `Trainer` 身上的安全标志位（例如上文代码中暗示的 `self._should_stop = True`），强势地“下克上”叫停主干循环中止训练！这极大地保证了代码逻辑的清晰性。

---

## 📖 补充阅读

### 训练框架的抽象层次

不同框架对训练循环的抽象层次不同：

| 框架 | 抽象层次 | 灵活性 | 学习曲线 |
|------|---------|---------|---------|
| 纯 sklearn | 最高（`model.fit(X, y)` 一行搞定） | 低 | ⭐ |
| 本作业的 Trainer | 中高（自定义回调） | 中 | ⭐⭐ |
| PyTorch Lightning | 中（模块化训练循环） | 中高 | ⭐⭐⭐ |
| 纯 PyTorch | 最低（手写训练循环） | 最高 | ⭐⭐⭐⭐ |

本作业的 Trainer 设计参考了 Keras/Lightning 的回调系统，但简化了很多。在深度学习场景下，建议直接使用 PyTorch Lightning。

推荐阅读：
- [PyTorch Lightning 设计哲学](https://lightning.ai/docs/pytorch/stable/) — 了解工业级训练框架
- [Keras Callback 文档](https://keras.io/api/callbacks/) — 回调系统的原型设计
- [HuggingFace Trainer](https://huggingface.co/docs/transformers/main_classes/trainer) — NLP 领域最流行的训练器

### 回调模式 vs 钩子模式

回调（Callback）本质上是一种**观察者模式**——训练器在特定时间点通知所有已注册的回调。这个模式在软件工程中非常普遍：
- Web 框架中的**中间件（Middleware）**
- React 中的**生命周期钩子**
- Git 中的 **pre-commit / post-commit 钩子**

推荐阅读：
- [设计模式：观察者模式](https://refactoringguru.cn/design-patterns/observer) — 回调系统的理论基础

### Checkpoint 的持久化策略

在长时间训练中，CheckPoint 策略至关重要：
- **保存最优**：只保留验证指标最好的模型
- **定期保存**：每 N 轮保存一次（防崩溃）
- **保留最近 K 个**：避免磁盘空间爆炸
- **异步保存**：保存操作不阻塞训练

推荐阅读：
- [PyTorch 模型保存最佳实践](https://pytorch.org/tutorials/beginner/saving_loading_models.html)

---

## 📖 参考资源

- [PyTorch Lightning Trainer 设计理念](https://lightning.ai/docs/pytorch/stable/)
- [Keras Callbacks](https://keras.io/api/callbacks/)
