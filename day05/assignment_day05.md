# Day 05: 训练流水线构建 🏋️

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

