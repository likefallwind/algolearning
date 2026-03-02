# Day 03: 特征工程系统 ⚙️

![Day03 Assignment](assets/day03_assignment.png)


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

