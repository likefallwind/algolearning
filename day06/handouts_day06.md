# Day 06: 模型评估的工程化实现 📈

![Day06 Handout](assets/day06_handout.png)


## 🎯 学习目标

从单纯的"计算或者打印一个准确率"转变为**构建自动化的模型评估系统**，掌握指标的面向对象封装、交叉验证的工程化以及自动生成标准化评估报告。

---

## 📚 知识讲解

### 1. 为什么"会算准确率"还不够？

在单纯的数据科学实验中，我们可能习惯了这样的代码：

```python
from sklearn.metrics import accuracy_score, precision_score
print("Accuracy:", accuracy_score(y_true, y_pred))
print("Precision:", precision_score(y_true, y_pred))
```

但这在算法工程中会带来灾难：
- **难以复用**：每测试一个新模型，这段代码就要被复制粘贴一次。
- **难以集成**：零散的 `print` 无法被 MLOps 平台（如 MLflow）提取和追踪。
- **难以对比**：缺乏统一的输出格式，导致开发团队很难把 Model A 和 Model B 放在同一个维度对齐比较。

因此，我们需要将模型评估这件事情**组件化**、**工程化**。

### 2. 评估指标的标准化封装 (MetricsCalculator)

工程化的第一步是**将指标计算逻辑与模型本身解耦**。这就需要我们构建一个类似 `MetricsCalculator` 的独立组件。

- **输入标准化**：评估模块不需要关心模型架构，它的输入永远只是 `y_true`（真实标签）和 `y_pred`（模型预测值），这确保了模块可以评估任何类型的模型。
- **输出结构化**：提供统一的 `compute_all()` 接口，一次性返回所有关心的指标（如 `{"accuracy": 0.95, "f1": 0.94}`）。结构化的字典极其方便直接被存入数据库、序列化为 JSON、或是无缝对接到实验追踪工具中。

### 3. 可复用的交叉验证隔离 (CrossValidator)

单次划分的测试集结果可能存在较大偏倚，K-Fold 交叉验证（Cross Validation）在工程中尤为关键。

构建 `CrossValidator` 包装器的意义在于：
- **控制变量**：通过统一固定 `random_state` 和拆分逻辑（Fold 切分），确保所有模型都在完全相同的子数据集上被测试，实现 100% 的公平对比。
- **流程规范化**：将繁琐的循环、折叠训练代码封装到底层，上层调用者只需 `validator.validate(model, X, y)`，使评估流程不仅严谨，而且极度简洁。

### 4. 自动化模型报告生成 (ReportGenerator)

"不写测试"是工程大忌，但"手工贴数据写评估报告"则是效率的克星。

- **模型卡片 (Model Card) 理念**：每次训练不仅应该产出权重文件，还必须附带一份评估报告。
- **Markdown 的魅力**：代码自动生成的 Markdown 报告，不仅人眼可读性强，而且对 Git 版本控制非常友好。
- **图文并茂的自动化**：把诸如**混淆矩阵 (Confusion Matrix)** 的可视化逻辑封装到 `ReportGenerator` 中。模型一旦跑完，代码会自动将图表保存至 `reports/` 并在 Markdown 中挂载。这样，算法工程师可以将精力放在分析报告上，而不是画图排版上。

---

## 📖 补充阅读

### 指标选择的业务哲学

虽然封装了万能的 `MetricsCalculator`，但在进行业务决策时，不能唯 Accuracy 论：
- **垃圾邮件过滤**：选用 **Precision**。误报代价极高（正常邮件被删导致用户错过重大通知）。
- **疾病筛查系统**：选用 **Recall**。漏诊代价极高（错过早期治疗时机），宁可错杀不可放过。
- **类别极度不均衡（如欺诈检测）**：选用 **PR 曲线/AUC-PR** 而不看 Accuracy（全部猜正常也能拿 99% 准确率）。

### 离线评估 vs 在线评估

今天我们的自动化流水线关注的是**离线评估**（用历史存量数据测试）。当离线报告显示模型及格后，就会进入**在线评估**环节：
- **影子模式（Shadow Mode）**：新模型默默上线推理，但不影响真实业务结果，仅用于对比离线/在线分布差异（Training-Serving Skew）。
- **A/B Testing**：真实切分部分线上流量，查看商业指标（如点击率、转化率）是否真实提升（Day 14 会系统学习）。

---

## 📖 参考资源

- [Google 的模型卡片 (Model Cards) 设计思想](https://modelcards.withgoogle.com/about)
- [sklearn: 交叉验证的最佳实践](https://scikit-learn.org/stable/modules/cross_validation.html)
