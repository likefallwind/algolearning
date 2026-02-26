# Day 08: 模型序列化与版本管理 💾

## 🎯 学习目标

掌握模型的持久化存储、多格式序列化（joblib/ONNX）和版本管理。

---

## 📚 知识讲解

### 1. 序列化格式对比

| 格式 | 速度 | 跨语言 | 文件大小 | 适用场景 |
|------|------|--------|---------|----------|
| pickle | 快 | ❌ | 中 | 快速原型 |
| joblib | 最快 | ❌ | 小(压缩) | sklearn 模型 |
| ONNX | 中 | ✅ | 小 | 跨平台部署 |

### 2. joblib 序列化

```python
import joblib

# 保存
joblib.dump(model, "model.joblib")

# 加载
model = joblib.load("model.joblib")
```

### 3. ONNX 导出

```python
from skl2onnx import to_onnx
import numpy as np

# 导出
onnx_model = to_onnx(sklearn_model, X_sample.astype(np.float32))
with open("model.onnx", "wb") as f:
    f.write(onnx_model.SerializeToString())
```

### 4. 模型版本管理

```python
class ModelRegistry:
    """模型版本管理器。"""
    def register(self, model, version, metadata): ...
    def load(self, version): ...
    def list_versions(self): ...
    def get_latest(self): ...
```

---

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

## 📖 参考资源

- [ONNX 规范](https://onnx.ai/)
- [MLflow Model Registry](https://mlflow.org/docs/latest/model-registry.html)
