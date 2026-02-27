# Day 13: CI/CD 流水线 🔄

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

