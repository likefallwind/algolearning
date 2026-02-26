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

## 📖 参考资源

- [PyTorch Lightning Trainer 设计理念](https://lightning.ai/docs/pytorch/stable/)
- [Keras Callbacks](https://keras.io/api/callbacks/)
