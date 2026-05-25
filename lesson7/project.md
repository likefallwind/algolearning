# 第 7 节项目：超参数优化

## 你将学到什么

通过这个项目，你将亲手体验 搜索空间设计、Optuna Study 与 Objective、剪枝与最优配置导出 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

封装超参数优化器，定义搜索空间、运行多轮 trial，并输出最佳参数配置。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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
