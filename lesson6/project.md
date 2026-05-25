# 第 6 节项目：模型评估与报告

## 你将学到什么

通过这个项目，你将亲手体验 评估指标标准化、交叉验证、自动化评估报告 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

实现指标计算、交叉验证包装和报告生成器，让模型评估可以自动运行并输出可读结果。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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

模型训练完成后，需要系统化地评估其性能。你的任务是构建一个自动化评估系统，支持多种指标计算、交叉验证和报告自动生成。这将成为模型上线决策的依据——只有评估报告合格的模型才能进入部署流程。

---

### 任务 1：`src/evaluation/metrics.py` — 评估指标计算器

实现 `MetricsCalculator` 类，支持多种常用分类指标：

```python
class MetricsCalculator:
    """多指标评估器。"""

    def accuracy(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """计算准确率。"""

    def precision(self, y_true: np.ndarray, y_pred: np.ndarray, average: str = "weighted") -> float:
        """计算精确率。"""

    def recall(self, y_true: np.ndarray, y_pred: np.ndarray, average: str = "weighted") -> float:
        """计算召回率。"""

    def f1(self, y_true: np.ndarray, y_pred: np.ndarray, average: str = "weighted") -> float:
        """计算 F1 分数。"""

    def compute_all(self, y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
        """计算所有指标，返回字典。"""
```

> 💡 **提示**：所有指标都可以使用 `sklearn.metrics` 中对应的函数实现：
>
> | 方法 | sklearn 对应函数 |
> |------|-----------------|
> | `accuracy` | `accuracy_score(y_true, y_pred)` |
> | `precision` | `precision_score(y_true, y_pred, average=average)` |
> | `recall` | `recall_score(y_true, y_pred, average=average)` |
> | `f1` | `f1_score(y_true, y_pred, average=average)` |
>
> `compute_all` 方法应返回类似 `{"accuracy": 0.95, "precision": 0.93, "recall": 0.94, "f1": 0.93}` 的字典。

**验收**：
- 给定 `y_true = [0,1,1,0,1,0,1,1]` 和 `y_pred = [0,1,0,0,1,1,1,1]`，accuracy 约为 0.75（6/8 正确）
- `compute_all` 返回包含 `accuracy`、`precision`、`recall`、`f1` 四个键的字典

---

### 任务 2：`src/evaluation/cross_validation.py` — 交叉验证包装

实现 `CrossValidator` 类，封装 K-Fold 交叉验证：

```python
class CrossValidator:
    """K-Fold 交叉验证包装器。"""

    def __init__(self, n_folds: int = 5, shuffle: bool = True, random_state: int = 42) -> None:
        # 保存参数

    def validate(self, model: Any, X: np.ndarray, y: np.ndarray) -> dict[str, list[float]]:
        """执行交叉验证，返回每折的指标结果。"""
```

> 💡 **提示**：可使用 `sklearn.model_selection.cross_validate` 实现：
> ```python
> from sklearn.model_selection import cross_validate, KFold
> kf = KFold(n_splits=self.n_folds, shuffle=self.shuffle, random_state=self.random_state)
> results = cross_validate(model, X, y, cv=kf, scoring=["accuracy", "f1_weighted"])
> ```
> 返回格式形如 `{"accuracy": [0.93, 0.95, 0.91, ...], "f1": [0.92, 0.94, ...]}`。

---

### 任务 3：`src/evaluation/report.py` — 报告生成器

实现 `ReportGenerator` 类，自动生成 Markdown 格式的评估报告：

```python
class ReportGenerator:
    """生成 Markdown 格式的模型评估报告。"""

    def __init__(self, output_dir: str | Path = "reports") -> None:
        # 创建输出目录

    def generate(self, model_name: str, y_true, y_pred, metrics: dict) -> str:
        """生成评估报告，返回报告文件路径。"""

    def plot_confusion_matrix(self, y_true, y_pred, output_path: str | Path) -> None:
        """绘制并保存混淆矩阵图片。"""
```

> 💡 **提示**：
> - `generate` 方法应生成包含模型名称、指标汇总表的 Markdown 文件
> - `plot_confusion_matrix` 可使用 `sklearn.metrics.confusion_matrix` 获取矩阵数据，再用 `matplotlib` 绘制热力图：
>   ```python
>   import matplotlib.pyplot as plt
>   from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
>   cm = confusion_matrix(y_true, y_pred)
>   disp = ConfusionMatrixDisplay(cm)
>   disp.plot()
>   plt.savefig(output_path)
>   ```

---

## ✅ 最终验收

```bash
make install && make lint && make test
```

---

## 🌟 扩展挑战（可选）

1. 在 `MetricsCalculator` 中添加 AUC-ROC 指标（需要 `y_prob` 概率输入）
2. 在 `ReportGenerator` 中添加 ROC 曲线绘制
3. 实现多模型对比报告：在同一个报告中对比两个模型的各项指标
