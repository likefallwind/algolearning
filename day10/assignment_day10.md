# Day 10: Docker 容器化 🐳

## 📝 作业要求

#### 1. `Dockerfile` — 多阶段构建
#### 2. `docker-compose.yml` — 本地开发编排
#### 3. `docker-compose.test.yml` — 测试环境编排
#### 4. `.dockerignore` — 排除不需要的文件

---

## ✅ 验收标准

```bash
docker build -t ml-api .
docker-compose up -d
curl http://localhost:8000/health
make test  # 容器内测试也通过
```

