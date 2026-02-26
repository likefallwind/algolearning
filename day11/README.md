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
---

## 📖 补充阅读

### 延迟 vs 吞吐量的权衡

性能优化中最核心的权衡：
- **延迟（Latency）**：单个请求的响应时间（P50/P95/P99）
- **吞吐量（Throughput）**：单位时间处理的请求数（QPS/RPS）

批处理提高吞吐量但增加延迟（需要等待凑够一批）。实际系统需要根据 SLA 找到平衡点。

推荐阅读：
- [Google SRE: 延迟的分布](https://sre.google/sre-book/monitoring-distributed-systems/) — 为什么要看 P99 而不是平均值
- [高性能 Python](https://book.douban.com/subject/36840710/) — Python 性能优化的系统性教程

### 模型压缩技术

除了推理引擎优化，还可以从模型本身入手：
- **量化（Quantization）**：FP32 → INT8，速度提升 2-4 倍
- **剪枝（Pruning）**：去掉不重要的连接/神经元
- **蒸馏（Distillation）**：用大模型训练小模型
- **矩阵分解**：减少参数量

推荐阅读：
- [ONNX Runtime 量化教程](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html) — 实操指南
- [TensorRT 优化](https://developer.nvidia.com/tensorrt) — NVIDIA GPU 推理加速

### 性能分析工具

优化前先 profile，不要凭猜测优化：
- **cProfile**：Python 内置的函数级 profiler
- **py-spy**：低开销的采样式 profiler，可以分析生产环境
- **line_profiler**：逐行分析耗时
- **memory_profiler**：分析内存使用

推荐阅读：
- [py-spy 文档](https://github.com/benfred/py-spy) — 推荐的 Python profiler
- [Scalene](https://github.com/plasma-umass/scalene) — AI 驱动的性能分析器

---

## 📖 参考资源

- [ONNX Runtime](https://onnxruntime.ai/)
- [Locust 负载测试](https://locust.io/)
