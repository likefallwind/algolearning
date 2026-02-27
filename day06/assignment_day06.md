# Day 06: 模型评估与报告 📈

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

