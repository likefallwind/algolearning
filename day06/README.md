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

## 📖 参考资源

- [sklearn metrics 文档](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [matplotlib 可视化教程](https://matplotlib.org/stable/tutorials/)
