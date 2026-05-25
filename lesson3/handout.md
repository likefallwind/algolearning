# 第 3 节：特征工程系统

## 学习目标

能把特征处理写成可组合、可测试、可复用的 sklearn 风格组件。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. sklearn Pipeline 与 ColumnTransformer

Pipeline 的价值是让训练和推理共享同一套转换逻辑。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. 自定义 Transformer

`fit` 学习训练集统计量，`transform` 只应用这些统计量。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 数据泄露防护

所有会看见标签或测试集分布的处理都可能造成数据泄露。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：设计可复用的特征工程模块，把数值、类别和自定义转换串成可训练、可推理的一致流程。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 在全量数据上先标准化再切分训练测试集。
- 自定义 Transformer 不遵守 sklearn 的 `fit/transform` 接口。

## 本节工程要点速记

- Pipeline 的价值是让训练和推理共享同一套转换逻辑。
- `fit` 学习训练集统计量，`transform` 只应用这些统计量。
- 所有会看见标签或测试集分布的处理都可能造成数据泄露。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

## 🎯 学习目标

今天你将学会构建**可复用的特征工程模块**。在生产环境中，特征工程不能是散落在 Notebook 里的零散代码——它需要被封装为可序列化的 Pipeline，确保训练和推理时的特征处理完全一致。

完成今天的作业后，你将掌握：
- sklearn Pipeline 的设计理念与使用
- 自定义 Transformer 的编写（继承 `BaseEstimator`, `TransformerMixin`）
- 特征管道的序列化与重加载
- 训练/推理一致性的保障方法

---

## 📚 知识讲解

### 1. 为什么特征工程需要 Pipeline？

```
❌ 反面案例：Notebook 中的特征工程
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    # 但部署时忘了这个 scaler...推理结果全错！

✅ 正确做法：封装进 Pipeline
    pipeline = Pipeline([("scaler", StandardScaler()), ("model", LogisticRegression())])
    pipeline.fit(X_train, y_train)
    # 部署时只需要这一个 pipeline 对象
```

### 2. sklearn Pipeline 核心概念

**什么是 Pipeline（流水线）？**
我们可以把它想象成工厂里的自动化生产线。以往你需要手动一步步清洗数据、转换特征、训练模型，现在你可以把“数据处理工具”和“机器学习模型”像车厢一样首尾相连拼接起来。流水线建好后，你只需在入口投入原始数据，它就能自动跑完所有工序并直接输出最后的预测结果。

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer

# 数值特征处理
numeric_transformer = Pipeline([
    ("scaler", StandardScaler()),
])

# 类别特征处理
categorical_transformer = Pipeline([
    ("encoder", OneHotEncoder(handle_unknown="ignore")),
])

# 组合处理器
preprocessor = ColumnTransformer([
    ("num", numeric_transformer, ["age", "income"]),
    ("cat", categorical_transformer, ["category"]),
])
```

**如何使用 Pipeline？**
使用起来可以用三步概括：
1. **组装**：用列表的形式 `[("步骤名1", 预处理工具), ("步骤名2", 算法模型)]` 搭建流水线。
2. **训练**：只需要对整个流水线调用一次 `pipeline.fit(X_train, y_train)`，流水线就会自动让数据依次穿过前面的每个转换工序，最后喂给算法模型进行训练。
3. **预测**：使用时也只调用一次 `pipeline.predict(X_test)`，它会自动按之前的规则转换测试数据并做出精确预测，再也不用担心“测试前忘了做某个数据转化”。

**内部运转的核心规则**：
- 除最后一步外，前面所有的工序必须是能够修改数据的**转换器组件**（即代码必须要具备应对学习的 `fit` 和应对转换的 `transform` 能力）。
- 最后一步通常是**算法模型**（只需具备 `fit` 训练 和 `predict` 预测能力即可）。

### 3. 自定义 Transformer

**什么是 Transformer（转换器）？**
在 sklearn 的世界里，凡是可以把数据“变一个样子”的组件，都叫 Transformer（比如：专门把数字变成标准化的 `StandardScaler`、专门把文字类别变成 One-Hot 编码的 `OneHotEncoder`）。它们的核心特征就是一定拥有可以转换数据的 `.transform()` 方法。

**为什么要“自定义” Transformer？**
官方提供的工具只能做通用的标准数学处理。但在真实业务中，你经常需要加入**企业特有的业务逻辑**，比如“把大于99的值截断裁切”、“从身份证号码字符串里提取出年龄”、“利用正则清洗乱码文本”等。为了让这些个性化的逻辑也能无缝无感地接入上面讲的 Pipeline 自动化流水线，你就必须自己手动编写一个 Transformer 类。

```python
from sklearn.base import BaseEstimator, TransformerMixin
import numpy as np

class OutlierClipper(BaseEstimator, TransformerMixin):
    """将特征值裁剪到指定百分位范围。"""

    def __init__(self, lower_percentile: float = 1.0, upper_percentile: float = 99.0):
        self.lower_percentile = lower_percentile
        self.upper_percentile = upper_percentile

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> "OutlierClipper":
        self.lower_bound_ = np.percentile(X, self.lower_percentile, axis=0)
        self.upper_bound_ = np.percentile(X, self.upper_percentile, axis=0)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return np.clip(X, self.lower_bound_, self.upper_bound_)
```

**关键约定**：
- 继承 `BaseEstimator`（自动获得 `get_params`/`set_params`）+ `TransformerMixin`（自动获得 `fit_transform`）
- `__init__` 参数**不能有可变默认值**
- `fit` 学到的属性以 `_` 结尾（如 `lower_bound_`）
- `fit` 必须返回 `self`

### 4. 特征重要性

```python
from sklearn.ensemble import RandomForestClassifier
import pandas as pd

# 使用随机森林获取特征重要性
model = RandomForestClassifier().fit(X_train, y_train)
importances = pd.Series(
    model.feature_importances_,
    index=feature_names
).sort_values(ascending=False)
```

---

## 📖 补充阅读

### 1. 避免数据泄露（Data Leakage）的核心武器

数据泄露是指在训练模型时，不小心让模型提前“看到”了测试集或测试环境的信息，导致模型在测试集上表现极好（得分虚高），上线后却一塌糊涂。
比如：如果你先把**整个完整的数据集**都做了标准化（算出了全局平均值），然后再拆分训练集和测试集，这就是最典型的数据泄露——因为测试集的数据悄悄混入了全局平均值中，被模型提前知晓了。

**Pipeline 的价值**：当你把标准化这类的步骤放进 Pipeline 后，如果我们用它来做交叉验证 `cross_val_score(pipeline, X, y)`，Pipeline 会严谨地确保**每一次训练时，数据转换器仅仅只使用当前的那一份训练折数据来计算统计规则**，从根本机制上杜绝了数据泄露问题。

- [Data Leakage and Pipeline (Kaggle教程)](https://www.kaggle.com/code/alexisbcook/data-leakage)

### 2. 玩转 ColumnTransformer 处理复杂表格

前面的代码里我们给出了一个小段的 `ColumnTransformer` 用法。但在实际项目中，从数据库拉出来的数据表往往多达几十个特征列，不仅包含文本、日期、类别，还有各种类型的数值等。在这个环节官方提供了一个极其精彩的高级示例，展示了如何完美组装多条并行的 Pipeline 管道专门对付这些极其混杂的异构表格数据。

- [ColumnTransformer 处理异构数据的官方示例](https://scikit-learn.org/stable/auto_examples/compose/plot_column_transformer_mixed_types.html)

### 3. 怎么排查长长流水线里的 Bug？

想象一下你的 Pipeline 里疯狂塞满了十几个预处理清洗步骤，如果在第五步发生了数值溢出或者类型错误，该怎样抓取中间细节分析呢？sklearn 允许你直接提取流水线里的任何一个步骤：
- 可以使用 `pipeline.named_steps['步骤起的名字']` 直接单独抽取出那一个特定的 Transformer，看看它内部到底转换生成了什么（比如看看 StandardScaler 究竟算出了什么平均值）。
- 在 Jupyter Notebook 里，你可以加上一句神奇的代码： `sklearn.set_config(display="diagram")`，这样就能自动把深奥抽象的代码流水线渲染成非常直观美丽的交互式架构图。

- [Visualizing sklearn Pipelines (官方提供的图解渲染文档)](https://scikit-learn.org/stable/modules/compose.html#visualizing-composite-estimators)

---

## 📖 参考资源

- [sklearn Pipeline 官方文档](https://scikit-learn.org/stable/modules/compose.html)
- [自定义 Transformer 开发者教程](https://scikit-learn.org/stable/developers/develop.html)
- [ColumnTransformer 官方文档](https://scikit-learn.org/stable/modules/generated/sklearn.compose.ColumnTransformer.html)
