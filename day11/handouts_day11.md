# Day 11: 性能优化 ⚡

## 🎯 学习目标

优化模型推理性能，掌握请求批处理、缓存策略、ONNX Runtime 加速和负载测试。

---

## 📚 知识讲解

### 1. 动态批处理 (Dynamic Batching)

**概念与原理**：在机器学习模型推理（尤其是使用 GPU 的深度学习模型）中，单次前向传播处理一个样本（Batch Size = 1）往往无法充分利用硬件资源，导致吞吐量低下。动态批处理的核心思想是在服务端设置一个极短的等待窗口（如 10 毫秒），将在这个短时间内到达的多个独立并发请求收集起来，合并成一个批次（Batch）一次性送入模型推理，然后再将结果拆分返回给各自的客户端。

**优势**：极大地提高了系统的吞吐量（Throughput）和硬件利用率，同时通过等待阈值控制，保证了延迟（Latency）在可接受的范围内，是高性能推理服务的标配策略。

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

**概念与原理**：在真实的业务场景下，存在大量的长尾请求或重复查询（例如热门商品的推荐、固定参数的计算）。为了避免对相同输入反复进行昂贵的模型推理计算，可以使用缓存技术。LRU（Least Recently Used，最近最少使用）是一种经典的缓存淘汰算法，当缓存满时，优先清理最久未被访问的数据。

**优势**：命中缓存的请求可以达到微秒级响应，极大降低了平均延迟和服务器负载。Python 标准库的 `functools.lru_cache` 提供了非常简便的内存缓存实现。需要注意的是，缓存 Key 的设计必须唯一且能精确映射输入特征（通常对特征序列取 Hash 值）。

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

**概念与原理**：ONNX（Open Neural Network Exchange）是一个开放的机器学习模型格式标准。ONNX Runtime 是微软开源的高性能推理引擎。无论是使用 PyTorch 还是 scikit-learn 训练的模型，都可以导出为 ONNX 格式。ONNX Runtime 对运行时的计算图进行了深度优化（如算子融合、常量折叠），并且能无缝接入各种硬件后端的加速库（如 CUDA, TensorRT, OpenVINO）。

**优势**：相比于直接在 Python 环境中使用 PyTorch 或 scikit-learn 推理，使用 ONNX Runtime 通常可以获得数倍的速度提升，并且大幅降低内存占用，非常适合在生产环境中作为标准的推理后端。

```python
import onnxruntime as ort

session = ort.InferenceSession("model.onnx")
input_name = session.get_inputs()[0].name
result = session.run(None, {input_name: features.astype(np.float32)})
```

### 4. 负载测试 (Locust)

**概念与原理**：性能优化不能依靠经验猜想，而需要数据支撑。负载测试用于模拟多用户并发访问，从而观察系统在不同压力下的表现（如 QPS、平均延迟、99分位延迟、错误率等）。Locust 是一个基于 Python 的开源负载测试工具，通过编写纯 Python 脚本就能定义用户行为，并且支持分布式压测。

**应用场景**：在上线新模型、更改推理框架或调整批处理参数前后，通过 Locust 进行压测对比，寻找吞吐量与延迟的最佳平衡点（衡量系统容量阈值），确保系统满足 SLA（服务级别协议）要求。

```python
from locust import HttpUser, task

class PredictionUser(HttpUser):
    @task
    def predict(self):
        self.client.post("/predict", json={"features": [5.1, 3.5, 1.4, 0.2]})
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

