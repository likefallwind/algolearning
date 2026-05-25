# 第 12 节项目：监控与告警

## 你将学到什么

通过这个项目，你将亲手体验 Prometheus 指标、数据漂移检测、模型服务告警 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

定义模型服务指标和漂移检测器，为预测量、延迟、准确率和输入分布建立监控基础。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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
