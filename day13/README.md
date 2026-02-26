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

## 📖 参考资源

- [GitHub Actions 文档](https://docs.github.com/en/actions)
- [ML CI/CD 最佳实践](https://ml-ops.org/content/mlops-principles)
