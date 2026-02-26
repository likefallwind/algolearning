# Day 05: 训练流水线构建 🏋️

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

### 3. 回调系统设计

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

---

## 📝 作业要求

#### 1. `src/training/callbacks.py` — 回调系统
实现 `Callback` 基类、`EarlyStopping`、`ModelCheckpoint`。

#### 2. `src/training/trainer.py` — 训练器
实现 `Trainer` 类，支持 `fit/evaluate/predict`，集成回调系统。

#### 3. `src/training/checkpoint.py` — Checkpoint 管理
实现保存和加载训练状态的功能。

---

## ✅ 验收标准

```bash
make install && make lint && make test
```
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
