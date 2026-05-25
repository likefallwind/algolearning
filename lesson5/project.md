# 第 5 节项目：训练流水线构建

## 你将学到什么

通过这个项目，你将亲手体验 Trainer 抽象、Callback 回调机制、Checkpoint 与训练状态 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

实现一个训练器和回调系统，把训练主流程、日志、评估和检查点保存解耦。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

## 任务分解

### Task 1：阅读脚手架和测试
**目标：** 找出 `src/`、配置文件和 `test/` 中已经给出的接口与行为约束。
**提示：** 先运行一次测试，记录失败信息，再回到代码中定位 TODO 或缺失逻辑。

### Task 2：实现核心工程逻辑
**目标：** 围绕本节核心知识点补全项目代码或配置。
**提示：** 每次只实现一个小行为，并用最相关的测试验证。

### Task 3：完善质量检查
**目标：** 让本节项目通过格式、静态检查和单元测试。
**提示：** 优先使用 `make lint`、`make test` 或项目文档中的验收命令。

### Task 4：对照参考实现复盘
**目标：** 完成后再阅读 `answer/`，比较你的实现与参考实现的接口、边界处理和测试覆盖。
**提示：** 重点看设计差异，不要只看代码行数是否一致。

## 参考实现

完整参考实现放在本节 `answer/` 目录。建议先独立完成，再打开参考实现对照。

## 验收标准

- [ ] 能在本节目录内完成依赖安装或环境准备。
- [ ] 能通过本节 `project.md` 下方原始任务中的核心验收命令。
- [ ] 能说明本节 2-3 个核心知识点分别落在哪些代码或配置中。
- [ ] 能根据测试失败信息定位并修复问题。

## 挑战任务（选做）

- 为关键函数补充更严格的边界测试。
- 为项目增加一条真实工程中常见的错误输入，并给出清晰错误信息。
- 用 README 或注释记录一次你认为重要的工程取舍。

## 原项目任务说明

## 📝 作业要求

### 场景说明

在实际 ML 项目中，训练循环远不止 `model.fit(X, y)` 这么简单。你需要处理：中断恢复（Checkpoint）、早停策略（Early Stopping）、训练过程中灵活插入自定义逻辑（回调系统）。今天的任务就是构建一个模块化的训练器，将这些"可变"的辅助逻辑通过回调插件暴露出去，让训练器本身只关注核心训练流程。

---

### 任务 1：`src/training/callbacks.py` — 回调系统

实现 `Callback` 基类及两个具体回调：`EarlyStopping` 和 `ModelCheckpoint`。

#### 1.1 `Callback` 基类

已提供基类骨架，定义了以下钩子方法（可参考 handouts 中的观察者模式说明）：

| 方法 | 触发时机 | 参数 |
|------|---------|------|
| `on_epoch_start(epoch, logs)` | 每轮训练开始 | epoch 编号，日志字典 |
| `on_epoch_end(epoch, train_loss, val_metrics)` | 每轮训练结束 | epoch 编号，训练损失，验证指标字典 |
| `on_train_end(logs)` | 训练结束 | 日志字典 |
| `should_stop` (property) | Trainer 每轮检查 | 返回 `bool` |

#### 1.2 `EarlyStopping` — 早停回调

当监控指标连续 `patience` 轮不提升时，设置停止标志。

```python
class EarlyStopping(Callback):
    def __init__(self, monitor: str = "accuracy", patience: int = 5, mode: str = "max") -> None:
        # 需要维护的状态:
        #   self.monitor  — 监控的指标名
        #   self.patience — 容忍不提升的轮数
        #   self.mode     — "max"（越大越好）或 "min"（越小越好）
        #   self.best     — 历史最佳值（mode="max" 时初始化为 -inf，"min" 时为 inf）
        #   self.counter  — 连续不提升的轮数计数器
        #   self._should_stop — 是否应该停止的标志
```

> 💡 **提示**：`on_epoch_end` 中，从 `val_metrics` 字典取出 `self.monitor` 对应的值，与 `self.best` 比较。如果提升了，更新 `self.best` 并重置 `self.counter`；否则 `self.counter += 1`，当 `counter >= patience` 时设置 `_should_stop = True`。

#### 1.3 `ModelCheckpoint` — 模型检查点回调

在验证指标提升时保存模型到磁盘。

```python
class ModelCheckpoint(Callback):
    def __init__(self, filepath="best_model.joblib", monitor="accuracy", mode="max") -> None:
        # 需要维护:
        #   self.filepath — 保存路径
        #   self.monitor  — 监控指标
        #   self.mode     — "max" 或 "min"
        #   self.best     — 历史最佳值
        #   self.model    — 模型引用（可在 Trainer 中设置）
```

> 💡 **提示**：保存模型可使用 `joblib.dump(self.model, self.filepath)`。`ModelCheckpoint` 需要持有模型引用，可以在 `Trainer.fit` 开始前通过 `callback.model = self.model` 设置，也可以在 `on_epoch_end` 时通过其他方式传入。

**验收**：`EarlyStopping` 在指标不提升超过 `patience` 轮后 `should_stop` 返回 `True`；指标提升时重置计数器。

---

### 任务 2：`src/training/trainer.py` — 训练器

实现 `Trainer` 类，提供 `fit`、`evaluate`、`predict` 三个核心方法。

```python
class Trainer:
    def __init__(self, model: Any, callbacks: list[Callback] | None = None) -> None:
        # 保存 model 和 callbacks

    def fit(self, X_train, y_train, X_val=None, y_val=None, epochs=10) -> dict[str, list[float]]:
        """训练循环。返回训练历史 history。"""

    def evaluate(self, X, y) -> dict[str, float]:
        """评估模型，返回指标字典（至少包含 "accuracy"）。"""

    def predict(self, X) -> np.ndarray:
        """预测，返回预测结果数组。"""
```

#### `fit` 方法的训练循环流程

```
for epoch in range(epochs):
    1. 调用所有回调的 on_epoch_start(epoch)
    2. model.fit(X_train, y_train)  ← sklearn 模型直接 fit
    3. 计算 train_loss（可用 0.0 占位，sklearn 无原生 loss）
    4. 如果有验证数据，调用 self.evaluate(X_val, y_val) 获取 val_metrics
    5. 调用所有回调的 on_epoch_end(epoch, train_loss, val_metrics)
    6. 记录 history
    7. 检查所有回调的 should_stop，如果为 True 则 break
```

> 💡 **提示**：`evaluate` 方法可使用 `sklearn.metrics.accuracy_score` 计算准确率。`predict` 直接调用 `self.model.predict(X)` 即可。注意：当 `X_val` 为 `None` 时，不做验证评估，`val_metrics` 传空字典给回调。

**验收**：
- `trainer.fit(...)` 返回 `dict` 类型的训练历史
- `trainer.predict(X_test).shape == y_test.shape`
- `trainer.evaluate(X_test, y_test)` 返回包含 `"accuracy"` 的字典，值在 `[0, 1]` 范围内

---

## ✅ 最终验收

```bash
make install && make lint && make test
```

---

## 🌟 扩展挑战（可选）

1. 实现 `LoggingCallback`：每轮打印 epoch、train_loss、val_metrics
2. 让 `ModelCheckpoint` 支持 "只保留最近 K 个" checkpoint（避免磁盘爆炸）
3. 实现 `Trainer` 的 checkpoint 保存/恢复功能，支持从中断处继续训练
