# Day 08: 模型序列化与版本管理 💾

## 📝 作业要求

#### 1. `src/model_store/serializer.py` — 序列化器
支持 joblib 和 ONNX 两种格式的保存/加载。

#### 2. `src/model_store/registry.py` — 模型注册表
实现版本管理、元数据记录、MD5 校验。

#### 3. `src/model_store/signature.py` — 模型签名
自动记录模型的输入/输出 schema。

---

## ✅ 验收标准

```bash
make install && make lint && make test
```

