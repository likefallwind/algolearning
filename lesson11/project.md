# 第 11 节项目：性能优化

## 你将学到什么

通过这个项目，你将亲手体验 缓存策略、动态批处理、ONNX Runtime 与负载测试 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

实现预测缓存和批处理优化，并为服务性能建立可测量的延迟/吞吐指标。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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
