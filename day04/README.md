# Day 04: 实验追踪与配置管理 📊

## 🎯 学习目标

掌握使用 **Hydra** 管理实验配置和 **MLflow** 追踪实验指标，实现实验的可复现性。

---

## 📚 知识讲解

### 1. 配置管理的痛点

```python
# ❌ 硬编码参数
model = RandomForest(n_estimators=100, max_depth=5)
lr = 0.001
batch_size = 32

# ❌ argparse 地狱
parser.add_argument("--n_estimators", type=int, default=100)
parser.add_argument("--max_depth", type=int, default=5)
# ... 几十个参数 ...
```

### 2. Hydra — 优雅的配置管理

Hydra 使用 YAML 配置文件 + 命令行覆盖，支持配置组合和继承：

```yaml
# config/config.yaml
model:
  type: random_forest
  n_estimators: 100
  max_depth: 5

data:
  path: data/iris.csv
  test_size: 0.2

training:
  seed: 42
  cv_folds: 5
```

```python
import hydra
from omegaconf import DictConfig

@hydra.main(version_base=None, config_path="config", config_name="config")
def train(cfg: DictConfig) -> float:
    print(f"模型: {cfg.model.type}, 树数量: {cfg.model.n_estimators}")
    # ...
    return accuracy

# 命令行覆盖: python train.py model.n_estimators=200
```

### 3. MLflow — 实验追踪

```python
import mlflow

with mlflow.start_run():
    mlflow.log_param("model_type", "random_forest")
    mlflow.log_param("n_estimators", 100)
    mlflow.log_metric("accuracy", 0.95)
    mlflow.log_metric("f1_score", 0.93)
    mlflow.log_artifact("model.pkl")
```

MLflow 提供：
- **实验对比**：横向对比不同运行的指标
- **参数/指标追踪**：自动记录所有超参和结果
- **模型和工件存储**：保存模型文件和图表
- **Web UI**：`mlflow ui` 启动可视化界面

### 4. 可复现性保障

```python
import random
import numpy as np

def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    # 如果用 PyTorch: torch.manual_seed(seed)
```

---

## 📝 作业要求

### 任务：搭建实验管理系统

#### 1. `config/config.yaml` — 配置文件
定义模型、数据、训练的配置结构。

#### 2. `src/experiment/config.py` — 配置加载
```python
class ExperimentConfig:
    """实验配置包装类。支持从 YAML 加载和命令行覆盖。"""
```

#### 3. `src/experiment/tracker.py` — 实验追踪器
```python
class ExperimentTracker:
    """封装 MLflow 的实验追踪器。"""
    def start_run(self, run_name: str) -> None: ...
    def log_params(self, params: dict) -> None: ...
    def log_metrics(self, metrics: dict, step: int | None = None) -> None: ...
    def log_artifact(self, filepath: str) -> None: ...
    def end_run(self) -> None: ...
```

#### 4. `src/experiment/runner.py` — 实验运行器
```python
class ExperimentRunner:
    """整合配置+追踪的实验运行器。"""
    def run(self) -> dict[str, float]:
        """加载配置 → 设置种子 → 加载数据 → 训练 → 评估 → 记录"""
```

---

## ✅ 验收标准

```bash
make install && make lint && make test
# 额外: 运行实验后用 mlflow ui 查看结果
```

---

## 📖 补充阅读

### 实验可复现性的三个层次

1. **代码可复现**：Git 管理代码，固定依赖版本
2. **数据可复现**：DVC（Data Version Control）管理数据集版本
3. **环境可复现**：Docker 锁定运行环境

很多人只做了第 1 层，但真正的可复现性需要三层全覆盖。MLflow 帮助记录实验元数据，而 Hydra 帮助管理配置——两者结合可以大幅提升可复现性。

推荐阅读：
- [DVC 文档](https://dvc.org/doc) — 数据版本控制工具
- [Weights & Biases](https://wandb.ai/) — 另一个流行的实验追踪工具，对比 MLflow
- [Neptune.ai](https://neptune.ai/) — 企业级实验管理平台

### 配置管理方案对比

| 工具 | 特点 | 适用场景 |
|------|------|----------|
| argparse | Python 内置，简单直接 | 小脚本 |
| click/typer | 更友好的 CLI 框架 | CLI 工具 |
| Hydra | YAML 配置 + 命令行覆盖 + 配置组合 | ML 实验 |
| python-dotenv | 环境变量管理 | 部署配置 |
| dynaconf | 多环境 + 多格式 | 复杂应用 |

推荐阅读：
- [Hydra 基础教程](https://hydra.cc/docs/tutorials/basic/your_first_app/simple_cli/) — 从零开始
- [OmegaConf 文档](https://omegaconf.readthedocs.io/) — Hydra 底层使用的配置库
- [12-Factor App 配置原则](https://12factor.net/config) — 云原生应用的配置最佳实践

### MLflow vs 其他追踪工具

MLflow 是开源免费的，但也有一些商业替代品值得了解：
- **MLflow**：开源、自托管、功能全面
- **W&B (Weights & Biases)**：云端、可视化更强、协作更好
- **CometML**：云端、自动代码追踪
- **TensorBoard**：专注于深度学习可视化

推荐阅读：
- [MLflow Tracking 快速入门](https://mlflow.org/docs/latest/getting-started/intro-quickstart/index.html)
- [实验追踪工具对比](https://neptune.ai/blog/best-ml-experiment-tracking-tools) — 各工具优劣势对比

---

## 📖 参考资源

- [Hydra 文档](https://hydra.cc/)
- [MLflow 文档](https://mlflow.org/docs/latest/index.html)
- [OmegaConf 文档](https://omegaconf.readthedocs.io/)
