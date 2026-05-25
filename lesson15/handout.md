# 第 15 节：综合项目：端到端 MLOps 流水线

## 学习目标

能把分散的工程能力组织成一个可运行、可测试、可交付的完整 MLOps 项目。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. 端到端系统集成

综合项目的重点是接口一致和模块协作，而不是重复实现单点功能。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. 生产级信用风险评估

每个子系统都应有清晰输入、输出和验收标准。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. MLOps 闭环验收

最终交付要能被他人安装、运行、测试和审阅。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：整合前 14 节能力，构建一个覆盖数据、训练、评估、部署、监控、CI/CD 和 A/B 测试的信用风险评估系统。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 只堆功能文件，没有清晰目录和运行入口。
- 各模块单独能跑，但端到端流程无法串通。

## 本节工程要点速记

- 综合项目的重点是接口一致和模块协作，而不是重复实现单点功能。
- 每个子系统都应有清晰输入、输出和验收标准。
- 最终交付要能被他人安装、运行、测试和审阅。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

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
