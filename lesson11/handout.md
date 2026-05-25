# 第 11 节：性能优化

## 学习目标

能识别模型服务瓶颈，并用缓存、批处理和推理引擎优化响应性能。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. 缓存策略

缓存适合重复请求高、结果稳定的推理场景。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. 动态批处理

批处理用少量延迟换吞吐，适合高并发服务。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. ONNX Runtime 与负载测试

性能优化必须用负载测试验证，不能凭感觉判断。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：实现预测缓存和批处理优化，并为服务性能建立可测量的延迟/吞吐指标。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 没有缓存失效策略，导致旧模型结果被继续返回。
- 只优化平均延迟，忽略 P95/P99 尾部延迟。

## 本节工程要点速记

- 缓存适合重复请求高、结果稳定的推理场景。
- 批处理用少量延迟换吞吐，适合高并发服务。
- 性能优化必须用负载测试验证，不能凭感觉判断。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

## 🎯 学习目标

优化模型推理性能，掌握请求批处理、缓存策略、ONNX Runtime 加速和负载测试。

---

## 📚 知识讲解

### 1. 动态批处理 (Dynamic Batching)

**概念与原理**：在机器学习模型推理（尤其是使用 GPU 的深度学习模型）中，单次前向传播处理一个样本（Batch Size = 1）往往无法充分利用硬件资源，导致吞吐量低下。动态批处理的核心思想是在服务端设置一个极短的等待窗口（如 10 毫秒），将在这个短时间内到达的多个独立并发请求收集起来，合并成一个批次（Batch）一次性送入模型推理，然后再将结果拆分返回给各自的客户端。

**优势**：极大地提高了系统的吞吐量（Throughput）和硬件利用率，同时通过等待阈值控制，保证了延迟（Latency）在可接受的范围内，是高性能推理服务的标配策略。

```python
import asyncio
import time
from collections import deque

class DynamicBatcher:
    """将多个独立并发请求合并为一个批次处理的核心逻辑。"""

    def __init__(self, model, max_batch_size=32, max_wait_ms=10):
        self.model = model
        self.queue = deque()
        self.max_batch_size = max_batch_size
        self.max_wait_ms = max_wait_ms / 1000.0  # 毫秒转换为秒
        # 启动一个后台异步任务，专门负责消费队列进行批处理
        self._task = asyncio.create_task(self._process_loop())

    async def process_request(self, params):
        """客户端调用的接口：将单条请求放入队列，并异步等待属于自己的结果"""
        future = asyncio.Future()
        self.queue.append((params, future))
        return await future  # 在这里挂起，直到后台循环把结果填入 future

    async def _process_loop(self):
        """后台运行的死循环：不断从队列里取数据、攒批次、送入模型并派发结果"""
        while True:
            if not self.queue:
                await asyncio.sleep(0.001)  # 队列为空时稍微让出 CPU
                continue

            batch_params = []
            futures = []
            start_time = time.time()

            # 攒批次的两个触发条件：1. 没达到最大批次大小 而且 2. 没超时
            while len(batch_params) < self.max_batch_size:
                if time.time() - start_time >= self.max_wait_ms:
                    break  # 超时了，即使只有两三个请求，也不能再等了

                if self.queue:
                    req_params, req_future = self.queue.popleft()
                    batch_params.append(req_params)
                    futures.append(req_future)
                else:
                    await asyncio.sleep(0.001)  # 等待新请求加入

            # 如果成功攒够了一批（无论是达到数量还是超时）
            if batch_params:
                # 【核心】：将这一小批数据送给模型一次性预测，利用 GPU 向量化并行的优势！
                batch_results = self.model.predict_batch(batch_params)

                # 将预测结果分别还给原本处于等待状态的各个请求
                for future, result in zip(futures, batch_results):
                    future.set_result(result)
```

### 2. LRU 缓存

**概念与原理**：在真实的业务场景下，存在大量的长尾请求或重复查询（例如热门商品的推荐、固定参数的计算）。为了避免对相同输入反复进行昂贵的模型推理计算，可以使用缓存技术。LRU（Least Recently Used，最近最少使用）是一种经典的缓存淘汰算法，当缓存满时，优先清理最久未被访问的数据。

**优势**：命中缓存的请求可以达到微秒级响应，极大降低了平均延迟和服务器负载。Python 标准库的 `functools.lru_cache` 提供了非常简便的内存缓存实现。需要注意的是，缓存 Key 的设计必须唯一且能精确映射输入特征（通常对特征序列取 Hash 值）。

```python
import time
import hashlib
from functools import lru_cache

# 模拟一个非常耗时的模型推理过程
def expensive_model_predict(features: list) -> int:
    print(f"  [模型计算中...] 正在处理特征: {features}")
    time.sleep(1)  # 模拟推理耗时 1 秒
    return sum(features)  # 假装这是预测结果

# 1. 设计缓存 Key
# 输入特征通常是 list 或 dict，而离散的缓存字典要求 Key 必须是可哈希的（str 或 tuple）。
# 对于可能很长或者有微小浮点数差异的特征序列，将其转换为固定长度的 Hash 字符串是个好习惯。
def get_cache_key(features: tuple[float, ...]) -> str:
    return hashlib.md5(str(features).encode()).hexdigest()

# 2. 挂载 LRU 缓存装饰器
# maxsize=1000 表示内存里最多存 1000 条结果，满了就会把最旧未访问的数据踢掉。
@lru_cache(maxsize=1000)
def cached_predict(features_hash: str, features: tuple) -> int:
    # 只有当 features_hash 不在缓存里时，才会真正进入这个函数执行
    return expensive_model_predict(list(features))

# ====== 使用示例 ======
def api_endpoint(features: list):
    """模拟一个 API 接口的处理逻辑"""
    print(f"收到请求，输入特征: {features}")

    start_time = time.time()

    # 将 list 转为 tuple，因为 tuple 才是安全的不可变对象（Immutable），可以参与生成 hash
    features_tuple = tuple(features)
    f_hash = get_cache_key(features_tuple)

    # 调用带有缓存的函数
    result = cached_predict(f_hash, features_tuple)

    cost_time = time.time() - start_time
    print(f"返回结果: {result} | 耗时: {cost_time:.4f} 秒\n")

if __name__ == "__main__":
    # 第一次请求 [1, 2, 3]，没有缓存，需要真实计算（耗时 1 秒）
    api_endpoint([1, 2, 3])

    # 不同的请求 [4, 5, 6]，没有缓存，需要真实计算（耗时 1 秒）
    api_endpoint([4, 5, 6])

    # 第二次请求 [1, 2, 3]，此时缓存命中！直接从内存返回结果（耗时 0.0000 秒级）
    api_endpoint([1, 2, 3])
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
