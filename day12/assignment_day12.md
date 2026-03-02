# Day 12: 监控与告警 📡

![Day12 Assignment](assets/day12_assignment.png)


## 📝 作业要求

### 场景说明

模型上线后，最怕的不是模型不好用，而是**模型悄悄变差了你却不知道**。数据分布会随时间变化（数据漂移），用户行为会改变（概念漂移），系统性能会退化。今天你将构建一个监控系统，包含 Prometheus 指标采集、数据漂移检测和 Grafana 仪表盘。

---

### 任务 1：`src/monitoring/metrics.py` — Prometheus 指标定义

使用 `prometheus_client` 定义关键监控指标：

```python
from prometheus_client import Counter, Histogram, Gauge

# 预测总数（按模型版本分组）
PREDICTION_COUNT = Counter("prediction_total", "Total predictions", ["model_version"])

# 预测延迟分布
PREDICTION_LATENCY = Histogram("prediction_latency_seconds", "Prediction latency")

# 当前模型准确率（可动态更新）
MODEL_ACCURACY = Gauge("model_accuracy", "Current model accuracy")
```

> 💡 **Prometheus 指标类型速查**：
>
> | 类型 | 用途 | 操作方法 |
> |------|------|---------|
> | `Counter` | 只增不减的计数器 | `.inc()`, `.labels(version="v1").inc()` |
> | `Histogram` | 观测值分布（如延迟） | `.observe(0.05)` |
> | `Gauge` | 可增可减的瞬时值 | `.set(0.95)`, `.inc()`, `.dec()` |

---

### 任务 2：`src/monitoring/drift.py` — 数据漂移检测器

实现 `DriftDetector` 类，支持 KS 检验和 PSI 两种漂移检测方法：

```python
class DriftDetector:
    """数据漂移检测器。"""

    def __init__(self, reference_data: np.ndarray, threshold: float = 0.05) -> None:
        # 保存基准数据（训练集）和阈值

    def detect_ks(self, current_data: np.ndarray) -> dict[str, object]:
        """KS 检验：对每个特征独立检测分布变化。
        Returns: {"is_drifted": bool, "feature_results": [...]}
        """

    def calculate_psi(self, current_data: np.ndarray, n_bins: int = 10) -> dict[str, object]:
        """PSI 检验：计算每个特征的 Population Stability Index。
        PSI < 0.1: 无显著变化 | 0.1-0.25: 中等变化 | >= 0.25: 显著变化
        Returns: {"psi_values": list[float], "is_drifted": bool}
        """
```

> 💡 **KS 检验实现提示**：
> ```python
> from scipy.stats import ks_2samp
>
> def detect_ks(self, current_data):
>     feature_results = []
>     any_drifted = False
>     for i in range(self.reference_data.shape[1]):  # 遍历每个特征
>         stat, p_value = ks_2samp(self.reference_data[:, i], current_data[:, i])
>         drifted = p_value < self.threshold
>         any_drifted = any_drifted or drifted
>         feature_results.append({
>             "feature_idx": i, "statistic": stat, "p_value": p_value, "drifted": drifted
>         })
>     return {"is_drifted": any_drifted, "feature_results": feature_results}
> ```

> 💡 **PSI 实现提示**：
> 1. 将基准数据按分位数分成 `n_bins` 个桶
> 2. 计算当前数据在每个桶中的占比
> 3. PSI = Σ (actual% - expected%) × ln(actual% / expected%)
> 4. 整体 `is_drifted = any(psi >= 0.25)`

**验收**：
- 两组相同分布的数据 → `is_drifted = False`
- 两组明显不同分布的数据（如均值从 0 变到 5） → `is_drifted = True`
- PSI 检测也应给出一致的结论

---

### 任务 3：`docker-compose.yml` — Prometheus + Grafana 部署（可选）

```yaml
services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
```

---

### 任务 4：`grafana/dashboard.json` — Grafana 仪表盘配置（可选）

配置展示预测延迟、请求量、模型准确率等面板。

---

## ✅ 最终验收

```bash
make install && make lint && make test
# 启动监控栈（可选）: docker-compose up -d
# 访问 Grafana: http://localhost:3000
```

---

## 🌟 扩展挑战（可选）

1. 实现基于 PSI 的告警机制：PSI 超过阈值时发送告警
2. 添加特征维度的漂移可视化：绘制每个特征的分布对比图
3. 实现滑动窗口漂移检测，支持实时监控
