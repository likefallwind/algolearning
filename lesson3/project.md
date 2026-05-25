# 第 3 节项目：特征工程系统

## 你将学到什么

通过这个项目，你将亲手体验 sklearn Pipeline 与 ColumnTransformer、自定义 Transformer、数据泄露防护 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

设计可复用的特征工程模块，把数值、类别和自定义转换串成可训练、可推理的一致流程。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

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
