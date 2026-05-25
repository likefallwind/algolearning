# 第 4 节：实验追踪与配置管理

## 学习目标

能让一次实验的配置、代码入口、指标和模型产物被复现和对比。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. Hydra 配置分层

配置管理解决的是参数来源混乱和实验不可复现。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. MLflow 实验追踪

MLflow 记录每次 run 的参数、指标和 artifact。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 可复现训练记录

随机种子、数据版本和依赖版本是复现链条的一部分。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：搭建实验管理系统，用配置文件驱动训练参数，并记录指标、参数和产物。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 只保存最终分数，不保存对应配置。
- 把配置散落在命令行、脚本常量和 notebook 单元格里。

## 本节工程要点速记

- 配置管理解决的是参数来源混乱和实验不可复现。
- MLflow 记录每次 run 的参数、指标和 artifact。
- 随机种子、数据版本和依赖版本是复现链条的一部分。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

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

### 4. 为什么将 Hydra 与 MLflow 结合使用？（黄金搭档）

在现代算法工程（如 MLOps 实践）中，这两个工具是完美的互补：

**Hydra 负责“输入”，MLflow 负责“记录和输出”。**

1. **代码与配置解耦，完整记录实验条件**：Hydra 管理了所有的实验设置，可以直接将 Hydra 解析出的配置字典传递给 `mlflow.log_params()`，在 MLflow 中完整查阅本次实验参数。
2. **极佳的实验可复现性（Reproducibility）**：当在 MLflow 面板中看到某个表现卓越的实验后，只需提取其记录的参数，利用 Hydra 的命令行覆盖功能原样启动，就能完美复现。
3. **自动化超参数搜索与可视化追踪**：使用 Hydra 的 `-m`（Multirun）命令同时启动多组超参训练时，MLflow 会自动为这些任务创建不同的 Run 并绘制图表，通过 Web UI 即可轻松比对选出最佳组合。

**典型的工作流（Workflow）示意：**

```python
import hydra
from omegaconf import DictConfig
import mlflow

@hydra.main(version_base=None, config_path="config", config_name="config")
def train(cfg: DictConfig):
    # 1. 开启 MLflow 实验记录
    with mlflow.start_run():
        # 2. 将 Hydra 配置记录到 MLflow
        mlflow.log_params(cfg)

        # 3. 提取参数进行模型训练 (例如: lr = cfg.model.learning_rate)
        # ... 训练代码 ...

        # 4. 记录训练结果指标
        mlflow.log_metric("accuracy", 0.95)

        # 5. 保存模型文件或其它产出
        mlflow.log_artifact("model.pkl")

if __name__ == "__main__":
    train()
```

### 5. 代码层面的可复现性保障

```python
import random
import numpy as np

def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    # 如果用 PyTorch: torch.manual_seed(seed)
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
