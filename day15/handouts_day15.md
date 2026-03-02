# Day 15: 综合项目 - 端到端 MLOps 流水线 🏆

![Day15 Handout](assets/day15_handout.png)


## 🎯 学习目标

整合 Day 1-14 所有知识点，构建一个**完整的端到端 MLOps 流水线**。

---

## 📚 知识回顾

过去 14 天，你不仅学习了各种工具（如 FastAPI, Docker, MLflow），更深刻理解了将机器学习模型推向生产环境的系统性工程思维。具体来说，你掌握了以下四大阶段的闭环能力：

| 阶段 | 核心理念与覆盖能力 |
|------|--------------------|
| 🟢 **基础工程化** | **理念**：告别杂乱的 Jupyter Notebook，走向模块化与可复现。<br>**能力**：项目规范化结构、可控数据流管道、Scikit-learn 特征工程 Pipeline、MLflow 实验追踪。 |
| 🔵 **模型工程化** | **理念**：训练不是终点，交付稳定可靠的模型产物才是。<br>**能力**：重构训练流水线框架、多维度模型评估报告自生成、Optuna 科学超参搜索、模型文件安全序列化。 |
| 🟠 **部署与服务化** | **理念**：让模型真正创造业务价值，应对真实流量冲击。<br>**能力**：FastAPI 高性能微服务封装、Docker 容器化交付、ONNX 集成与服务端批处理优化、Prometheus+Grafana 性能与数据漂移立体监控。 |
| 🔴 **高级主题** | **理念**：拥抱不确定性，用工程保障质量和迭代速度。<br>**能力**：GitHub Actions 驱动的 ML 系统质量门控、科学严谨的线上 A/B Testing 实验机制。 |

---

## 📖 补充阅读

### ML 系统设计思维

构建完整 ML 系统不只是"把代码串起来"，还需要系统性思考：

**数据飞轮**：好模型 → 好产品 → 更多用户 → 更多数据 → 更好的模型。设计系统时要考虑如何收集用户反馈形成闭环。

**技术债务**：Google 著名论文 [Hidden Technical Debt in ML Systems](https://proceedings.neurips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html) 指出，ML 系统中真正的模型代码只占很小一部分，大量代码用于数据处理、特征工程、监控、部署等。

推荐阅读：
- [Designing Machine Learning Systems](https://www.oreilly.com/library/view/designing-machine-learning/9781098107956/) — Chip Huyen 的经典著作
- [ML Systems Design](https://stanford-cs329s.github.io/) — Stanford CS329S 课程

### 职业发展方向

掌握算法工程化后，你可以发展的方向：

| 方向 | 核心技能 | 代表公司 |
|------|---------|---------|
| ML Engineer | 模型训练 + 部署 | Google, Meta |
| MLOps Engineer | 平台 + 自动化 | Netflix, Uber |
| Data Engineer | 数据管道 + 基础设施 | Airbnb, Spotify |
| Research Engineer | 论文复现 + 工程化 | DeepMind, OpenAI |

推荐阅读：
- [ML Engineer vs Data Scientist](https://blog.ml.cmu.edu/2020/08/31/1-702/) — CMU 的对比分析
- [Chip Huyen: ML 面试指南](https://huyenchip.com/ml-interviews-book/) — 免费电子书

### 推荐书单

| 书名 | 重点 | 难度 |
|------|------|------|
| 《机器学习系统设计》Chip Huyen | 系统设计全局观 | ⭐⭐⭐ |
| 《Reliable ML》Cathy Chen 等 | 可靠性和运维 | ⭐⭐⭐⭐ |
| 《Fluent Python》Luciano Ramalho | Python 高级用法 | ⭐⭐⭐ |
| 《Clean Code》Robert C. Martin | 代码规范 | ⭐⭐ |
| 《The Pragmatic Programmer》| 工程师成长 | ⭐⭐ |

### 推荐在线资源

- [Made With ML](https://madewithml.com/) — 最好的免费 MLOps 教程
- [Full Stack Deep Learning](https://fullstackdeeplearning.com/) — 深度学习全栈课程
- [MLOps Community](https://mlops.community/) — MLOps 社区和播客
- [Awesome MLOps](https://github.com/visenger/awesome-mlops) — MLOps 资源汇总

---

## 📖 参考资源

- [MLOps 成熟度模型](https://ml-ops.org/content/mlops-principles)
- [Google ML Engineering Best Practices](https://developers.google.com/machine-learning/guides/rules-of-ml)
- [Made With ML](https://madewithml.com/)

---

🎉 **恭喜你完成了 15 天的算法工程化训练营！** 你已经具备了将 AI 算法从实验室搬到生产环境的核心能力。

