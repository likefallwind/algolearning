# Day 03: 特征工程系统 ⚙️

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

**Pipeline 的核心规则**：
- 除最后一步外，所有步骤必须实现 `fit` + `transform` （即是 Transformer）
- 最后一步可以是 Estimator（只有 `fit`）
- 调用 `pipeline.fit()` 会依次 `fit_transform` 每步，最后 `fit` 最后一步
- 调用 `pipeline.predict()` 会依次 `transform` 每步，最后 `predict`

### 3. 自定义 Transformer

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

## 📝 作业要求

### 任务：设计可复用的特征工程模块

在 `src/feature_engineering/` 下完成以下代码：

#### 1. `transformers.py` — 自定义 Transformer

实现以下自定义 Transformer：

```python
class OutlierClipper(BaseEstimator, TransformerMixin):
    """异常值裁剪器。将超出百分位数范围的值裁剪。"""

class LogTransformer(BaseEstimator, TransformerMixin):
    """对数变换器。对特征做 log1p 变换，处理长尾分布。"""

class FeatureSelector(BaseEstimator, TransformerMixin):
    """特征选择器。基于方差阈值过滤低方差特征。
    fit 时学习每列方差，transform 时过滤低方差列。"""
```

#### 2. `pipeline.py` — 构建特征管道

```python
def create_feature_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
) -> ColumnTransformer:
    """创建特征处理管道。
    
    数值特征: OutlierClipper → StandardScaler
    类别特征: OneHotEncoder
    """

def create_full_pipeline(
    numeric_features: list[str],
    categorical_features: list[str],
    model_type: str = "logistic_regression",
) -> Pipeline:
    """创建完整的 预处理+模型 管道。"""
```

---

## ✅ 验收标准

```bash
make install && make lint && make test
```

---

## 🌟 扩展挑战（可选）

1. 实现 `PolynomialFeatureGenerator`：生成多项式交互特征
2. 实现管道的序列化和反序列化（使用 `joblib`）
3. 编写特征重要性分析函数

---

## 📖 参考资源

- [sklearn Pipeline 文档](https://scikit-learn.org/stable/modules/compose.html)
- [自定义 Transformer 教程](https://scikit-learn.org/stable/developers/develop.html)
- [ColumnTransformer 文档](https://scikit-learn.org/stable/modules/generated/sklearn.compose.ColumnTransformer.html)
