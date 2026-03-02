# Day 07: 超参数优化 🎯

![Day07 Assignment](assets/day07_assignment.png)


## 📝 作业要求

### 场景说明

手动调参费时费力，今天你将使用 **Optuna** 构建一个自动化超参数搜索系统。Optuna 基于贝叶斯优化（TPE 算法），比网格搜索和随机搜索更高效——它会根据历史实验结果"智能地"选择下一组参数进行尝试。

---

### 任务 1：`src/hpo/search_space.py` — 搜索空间定义

实现 `get_search_space` 函数，为不同模型类型返回超参数搜索空间配置：

```python
def get_search_space(model_type: str) -> dict[str, Any]:
    """获取指定模型类型的搜索空间定义。

    Args:
        model_type: 模型类型，支持 "random_forest", "gradient_boosting", "svm"

    Returns:
        搜索空间配置字典，每个 key 是超参名，值为 (type, *args) 元组
        例如: {"n_estimators": ("int", 50, 500), "max_depth": ("int", 3, 15)}

    Raises:
        ValueError: 不支持的模型类型
    """
```

需要支持的搜索空间示例：

| 模型类型 | 超参数 | 类型 | 范围 |
|---------|--------|------|------|
| `random_forest` | `n_estimators` | int | 50 - 500 |
| | `max_depth` | int | 3 - 15 |
| | `min_samples_split` | int | 2 - 20 |
| `gradient_boosting` | `n_estimators` | int | 50 - 500 |
| | `max_depth` | int | 3 - 10 |
| | `learning_rate` | float (log) | 1e-4 - 1e-1 |

> 💡 **提示**：对于不支持的 `model_type`，应抛出 `ValueError`。搜索空间的格式需要与 `optimizer.py` 中的 `trial.suggest_*` 调用匹配。

**验收**：
- `get_search_space("random_forest")` 返回的字典包含 `"n_estimators"` 和 `"max_depth"` 键
- `get_search_space("invalid_model")` 抛出 `ValueError`

---

### 任务 2：`src/hpo/optimizer.py` — 优化器

实现 `HyperparameterOptimizer` 类，封装 Optuna 优化流程：

```python
class HyperparameterOptimizer:
    def __init__(self, model_type: str = "random_forest", cv_folds: int = 5) -> None:
        # 保存 model_type 和 cv_folds

    def optimize(self, X: np.ndarray, y: np.ndarray, n_trials: int = 50) -> dict[str, Any]:
        """运行超参优化，返回最佳超参字典。"""

    def save_best_params(self, filepath: str) -> None:
        """将最佳参数保存为 YAML 文件。"""
```

#### `optimize` 方法实现思路

```python
import optuna

def optimize(self, X, y, n_trials=50):
    def objective(trial: optuna.Trial) -> float:
        # 1. 从搜索空间中采样超参
        space = get_search_space(self.model_type)
        params = {}
        for name, config in space.items():
            if config[0] == "int":
                params[name] = trial.suggest_int(name, config[1], config[2])
            elif config[0] == "float":
                params[name] = trial.suggest_float(name, config[1], config[2], log=True)

        # 2. 创建模型并交叉验证
        model = create_model(self.model_type, **params)
        score = cross_val_score(model, X, y, cv=self.cv_folds).mean()
        return score

    # 3. 创建 study 并优化
    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=n_trials)
    self.best_params = study.best_params
    return study.best_params
```

> 💡 **Optuna API 速查**：
> | 方法 | 用途 | 示例 |
> |------|------|------|
> | `trial.suggest_int(name, low, high)` | 整数参数 | `trial.suggest_int("n_estimators", 50, 500)` |
> | `trial.suggest_float(name, low, high, log=True)` | 浮点参数（对数采样） | `trial.suggest_float("lr", 1e-4, 1e-1, log=True)` |
> | `trial.suggest_categorical(name, choices)` | 类别参数 | `trial.suggest_categorical("kernel", ["rbf", "linear"])` |

#### `save_best_params` 方法

> 💡 **提示**：使用 PyYAML 将字典写入 YAML 文件：
> ```python
> import yaml
> with open(filepath, "w") as f:
>     yaml.dump(self.best_params, f)
> ```

**验收**：
- `optimizer.optimize(X, y, n_trials=5)` 返回包含 `"n_estimators"` 的字典
- `optimizer.save_best_params(filepath)` 生成 YAML 文件

---

### 任务 3：`src/hpo/config_writer.py` — 配置生成（可选）

将最佳超参自动写入 YAML 配置文件，格式化为可读的配置结构。

---

## ✅ 最终验收

```bash
make install && make lint && make test
```

---

## 🌟 扩展挑战（可选）

1. 为 `optimizer` 添加剪枝策略（`MedianPruner`），加速搜索过程
2. 实现可视化功能：绘制优化历史曲线（`optuna.visualization.plot_optimization_history`）
3. 支持并行化搜索（Optuna 原生支持多进程）
