# Day 11: 性能优化 ⚡

## 🎯 学习目标

优化模型推理性能，掌握请求批处理、缓存策略、ONNX Runtime 加速和负载测试。

---

## 📚 知识讲解

### 1. 动态批处理 (Dynamic Batching)

```python
import asyncio
from collections import deque

class DynamicBatcher:
    """将多个独立请求合并为一个批次处理。"""
    
    def __init__(self, model, max_batch_size=32, max_wait_ms=10):
        self.queue = deque()
        self.max_batch_size = max_batch_size
        self.max_wait_ms = max_wait_ms
```

### 2. LRU 缓存

```python
from functools import lru_cache
import hashlib

def get_cache_key(features: tuple[float, ...]) -> str:
    return hashlib.md5(str(features).encode()).hexdigest()

@lru_cache(maxsize=1000)
def cached_predict(features_hash: str, features: tuple) -> int:
    return model.predict([list(features)])[0]
```

### 3. ONNX Runtime 加速

```python
import onnxruntime as ort

session = ort.InferenceSession("model.onnx")
input_name = session.get_inputs()[0].name
result = session.run(None, {input_name: features.astype(np.float32)})
```

### 4. 负载测试 (Locust)

```python
from locust import HttpUser, task

class PredictionUser(HttpUser):
    @task
    def predict(self):
        self.client.post("/predict", json={"features": [5.1, 3.5, 1.4, 0.2]})
```

---

## 📝 作业要求

#### 1. `src/optimization/batcher.py` — 动态批处理器
#### 2. `src/optimization/cache.py` — 预测缓存
#### 3. `src/optimization/onnx_runner.py` — ONNX Runtime 推理
#### 4. `locustfile.py` — 负载测试脚本

---

## ✅ 验收标准

```bash
make install && make lint && make test
# 负载测试: locust -f locustfile.py
```

## 📖 参考资源

- [ONNX Runtime](https://onnxruntime.ai/)
- [Locust 负载测试](https://locust.io/)
