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

## 📖 参考资源

- [Hydra 文档](https://hydra.cc/)
- [MLflow 文档](https://mlflow.org/docs/latest/index.html)
- [OmegaConf 文档](https://omegaconf.readthedocs.io/)
