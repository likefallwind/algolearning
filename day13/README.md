# Day 13: CI/CD 流水线 🔄

## 🎯 学习目标

构建 ML 项目的 CI/CD 流水线，掌握 GitHub Actions、自动化测试和模型质量门控。

---

## 📚 知识讲解

### 1. ML CI/CD vs 传统 CI/CD

传统 CI/CD 只测代码。ML CI/CD 还需要：
- **数据验证**：训练数据是否符合预期
- **模型质量门控**：精度低于阈值不允许部署
- **模型版本管理**：每次部署记录模型版本

### 2. GitHub Actions 基础

```yaml
name: ML CI/CD
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: make install
      - run: make lint
      - run: make test
```

### 3. 模型质量门控

```yaml
  quality-gate:
    needs: test
    steps:
      - run: python evaluate.py
      - run: |
          accuracy=$(cat metrics.json | jq '.accuracy')
          if (( $(echo "$accuracy < 0.85" | bc -l) )); then
            echo "模型精度低于阈值，阻断部署"
            exit 1
          fi
```

---

## 📝 作业要求

#### 1. `.github/workflows/ci.yml` — CI 流水线
#### 2. `.github/workflows/cd.yml` — CD 流水线
#### 3. `scripts/evaluate_gate.py` — 质量门控脚本
#### 4. `Makefile` — 封装 CI 各步骤

---

## ✅ 验收标准

```bash
make lint && make test && make quality-gate
# GitHub Actions 流水线在 Push 后自动运行
```

---

## 📖 补充阅读

### ML CI/CD 的成熟度等级

Google 定义了 MLOps 的三个成熟度等级：

| 等级 | 特征 | 自动化程度 |
|------|------|-----------|
| **Level 0** | 手动实验、手动部署 | 无 |
| **Level 1** | 自动化训练管道 | 训练自动化 |
| **Level 2** | 自动化 CI/CD + 监控 + 重训练 | 全自动化 |

今天的作业目标是达到 Level 1-2 的能力。

推荐阅读：
- [Google MLOps 成熟度模型](https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning) — 业界标准参考
- [ML Engineering at Scale](https://www.oreilly.com/library/view/reliable-machine-learning/9781098106218/) — O'Reilly 的 ML 工程书

### 测试 ML 代码的特殊挑战

ML 代码的测试和传统软件不同：
- **非确定性**：随机种子影响结果
- **数据依赖**：需要测试数据 fixture
- **性能 assertion**：精度 > 0.85 这类"模糊断言"
- **训练时间**：完整训练太慢，需要快速冒烟测试

最佳实践：
- 用小数据集 + 少 epoch 做冒烟测试
- 固定随机种子保证可复现
- 分离单元测试和集成测试
- 质量门控只做一次完整评估

推荐阅读：
- [Testing ML Systems](https://madewithml.com/courses/mlops/testing/) — Made With ML 教程
- [pytest 进阶技巧](https://docs.pytest.org/en/stable/how-to/fixtures.html) — fixture, parametrize 等

### GitOps for ML

将 Git 作为所有变更的唯一真相来源——代码、配置、模型版本的变更都通过 Git PR 触发：
- **代码变更** → CI 自动测试 → PR 合并 → 自动部署
- **模型变更** → 质量门控 → 自动注册 → 灰度发布

推荐阅读：
- [GitOps 原则](https://opengitops.dev/) — GitOps 工作组的官方定义

---

## 📖 参考资源

- [GitHub Actions 文档](https://docs.github.com/en/actions)
- [ML CI/CD 最佳实践](https://ml-ops.org/content/mlops-principles)

