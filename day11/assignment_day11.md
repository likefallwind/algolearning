# Day 11: 性能优化 ⚡

![Day11 Assignment](assets/day11_assignment.png)


## 📝 作业要求

### 场景说明

API 已经部署且能工作了，但能应对高并发了吗？今天你将从三个维度优化推理性能：**预测缓存**（避免重复计算）、**动态批处理**（合并小请求为大批次）和 **ONNX Runtime 加速**（用优化引擎替代 sklearn 推理）。最后用负载测试验证优化效果。

---

### 任务 1：`src/optimization/cache.py` — 预测缓存

实现 `PredictionCache` 类，对相同输入进行去重，避免重复推理：

```python
class PredictionCache:
    """LRU 缓存式预测缓存。"""

    def __init__(self, model: Any, maxsize: int = 1000) -> None:
        # 保存模型引用
        # 初始化缓存字典（dict）和统计计数器（hits, misses）

    def predict(self, features: list[float]) -> int:
        """带缓存的预测：命中缓存直接返回，否则调用模型预测并写入缓存。"""

    @property
    def stats(self) -> dict[str, int]:
        """返回缓存统计：{"hits": 命中次数, "misses": 未命中次数, "size": 当前缓存大小}"""

    @staticmethod
    def _hash_features(features: list[float]) -> str:
        """计算特征向量的 MD5 哈希值（已提供）。"""
```

> 💡 **实现思路**：
> 1. 用 `dict` 作为缓存存储，key 为特征的 MD5 哈希值，value 为预测结果
> 2. `predict` 中先计算 hash，查缓存：命中则 `hits += 1`，未命中则调用模型预测、写入缓存、`misses += 1`
> 3. 可选：实现 LRU 淘汰策略（当 `len(cache) >= maxsize` 时删除最旧的条目）
>
> ```python
> def predict(self, features):
>     key = self._hash_features(features)
>     if key in self._cache:
>         self._hits += 1
>         return self._cache[key]
>     result = int(self.model.predict([features])[0])
>     self._cache[key] = result
>     self._misses += 1
>     return result
> ```

**验收**：
- 对同一输入预测两次，第二次应命中缓存（`stats["hits"] >= 1`）
- 对不同输入预测，应不命中（`stats["misses"] >= 2`）
- `stats` 包含 `hits`、`misses`、`size` 三个键

---

### 任务 2：`src/optimization/batcher.py` — 动态批处理器（可选）

实现 `DynamicBatcher`，将多个独立请求合并为一个批次处理，提高 GPU/CPU 利用率：

```python
class DynamicBatcher:
    def __init__(self, model, max_batch_size=32, max_wait_ms=10):
        # 请求队列 + 配置
```

---

### 任务 3：`src/optimization/onnx_runner.py` — ONNX Runtime 推理（可选）

使用 ONNX Runtime 替代 sklearn 进行推理，获得更高的推理速度：

```python
import onnxruntime as ort
session = ort.InferenceSession("model.onnx")
input_name = session.get_inputs()[0].name
result = session.run(None, {input_name: features.astype(np.float32)})
```

---

### 任务 4：`locustfile.py` — 负载测试脚本（可选）

```python
from locust import HttpUser, task

class PredictionUser(HttpUser):
    @task
    def predict(self):
        self.client.post("/predict", json={"features": [5.1, 3.5, 1.4, 0.2]})
```

> 💡 **提示**：运行 `locust -f locustfile.py`，然后访问 `http://localhost:8089` 查看压测界面。

---

## ✅ 最终验收

```bash
make install && make lint && make test
# 负载测试（可选）: locust -f locustfile.py
```

---

## 🌟 扩展挑战（可选）

1. 实现带 TTL（过期时间）的缓存策略
2. 用 `cProfile` 对比缓存开启/关闭时的延迟差异
3. 实现 ONNX Runtime 推理并与 sklearn 推理做性能对比
