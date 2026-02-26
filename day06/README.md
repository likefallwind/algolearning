# Day 06: 模型评估与报告 📈

## 🎯 学习目标

构建**自动化评估系统**，掌握多指标评估、交叉验证和评估报告自动生成。

---

## 📚 知识讲解

### 1. 评估指标体系

| 指标 | 公式 | 适用场景 |
|------|------|----------|
| Accuracy | (TP+TN)/(TP+TN+FP+FN) | 类别均衡时 |
| Precision | TP/(TP+FP) | 关注假阳性代价时（如垃圾邮件） |
| Recall | TP/(TP+FN) | 关注漏检代价时（如疾病诊断） |
| F1 | 2·P·R/(P+R) | 需平衡 P 和 R 时 |
| AUC-ROC | ROC 曲线下面积 | 阈值无关的二分类评估 |

### 2. 交叉验证

```python
from sklearn.model_selection import cross_validate

results = cross_validate(
    model, X, y, cv=5,
    scoring=["accuracy", "f1_weighted", "precision_weighted"],
    return_train_score=True,
)
```

### 3. 评估报告可视化

- **混淆矩阵热力图**：直观展示分类错误分布
- **ROC 曲线**：展示不同阈值下的 TPR/FPR 权衡
- **学习曲线**：诊断过拟合/欠拟合

---

## 📝 作业要求

#### 1. `src/evaluation/metrics.py` — 评估指标计算器
实现多指标评估器，支持 Accuracy、Precision、Recall、F1、AUC。

#### 2. `src/evaluation/cross_validation.py` — 交叉验证包装
实现 K-Fold 交叉验证，返回结构化的评估结果。

#### 3. `src/evaluation/report.py` — 报告生成器
自动生成 Markdown 评估报告（含混淆矩阵图、ROC 曲线图）。

---

## ✅ 验收标准

```bash
make install && make lint && make test
```
---

## 📖 补充阅读

### 指标选择的哲学

没有"最好"的评估指标，选择指标本质上是在表达**业务目标**：

| 业务场景 | 首选指标 | 原因 |
|---------|---------|------|
| 垃圾邮件过滤 | Precision | 误报代价高（正常邮件被删） |
| 疾病筛查 | Recall | 漏诊代价高（错过病人） |
| 推荐系统 | NDCG / MAP | 排序质量比分类更重要 |
| 欺诈检测 | AUC-PR | 类别极度不均衡 |

推荐阅读：
- [Google ML Crash Course: Classification](https://developers.google.com/machine-learning/crash-course/classification) — 指标选择指南
- [sklearn 评估指标全览](https://scikit-learn.org/stable/modules/model_evaluation.html) — 每种指标的数学定义

### 离线评估 vs 在线评估

今天学的都是**离线评估**——用历史数据评估。但在生产中，还需要**在线评估**：
- **A/B Testing**：真实用户流量对比（Day 14 会学）
- **影子模式（Shadow Mode）**：新模型同时运行但不影响结果
- **交叉对比**：线上指标 vs 离线指标是否一致

推荐阅读：
- [Netflix 的 A/B 测试实践](https://netflixtechblog.com/what-is-an-a-b-test-b08cc1b57962) — 业界标杆
- [关于模型评估的常见误区](https://machinelearningmastery.com/failure-of-accuracy-for-imbalanced-class-distributions/) — 为什么 Accuracy 可能是个陷阱

### 公平性指标

现代 ML 系统还需要关注**公平性**——模型是否对不同群体有偏见：
- **Demographic Parity**：各群体获得正向预测的比例应相同
- **Equalized Odds**：各群体的 TPR/FPR 应相同

推荐阅读：
- [Fairlearn 文档](https://fairlearn.org/) — 微软开源的公平性工具包
- [Google What-If Tool](https://pair-code.github.io/what-if-tool/) — 可视化模型公平性

---

## 📖 参考资源

- [sklearn metrics 文档](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [matplotlib 可视化教程](https://matplotlib.org/stable/tutorials/)
