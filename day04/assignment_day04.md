# Day 04: 实验追踪与配置管理 📊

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

#### 5. 额外: 运行实验后用 mlflow ui 查看结果

---

## ✅ 验收标准

```bash
make install && make lint && make test

```

