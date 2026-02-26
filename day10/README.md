# Day 10: Docker 容器化 🐳

## 🎯 学习目标

掌握使用 Docker 容器化 ML 服务，学习 Dockerfile 最佳实践、多阶段构建和 Docker Compose 编排。

---

## 📚 知识讲解

### 1. 为什么用 Docker？

- **环境一致性**：消除 "在我机器上能跑" 的问题
- **隔离性**：不同服务不互相影响
- **可移植性**：开发/测试/生产使用相同镜像
- **快速扩缩容**：配合 K8s 可弹性伸缩

### 2. Dockerfile 最佳实践

```dockerfile
# 多阶段构建：构建阶段
FROM python:3.11-slim AS builder
WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir .

# 运行阶段：更小的镜像
FROM python:3.11-slim AS runtime
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11 /usr/local/lib/python3.11
COPY src/ ./src/
EXPOSE 8000
CMD ["uvicorn", "serving.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 3. Docker Compose 编排

```yaml
version: "3.8"
services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./models:/app/models
    environment:
      - MODEL_PATH=/app/models/model.joblib
```

---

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

## 📖 参考资源

- [Dockerfile 最佳实践](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
- [Docker Compose 文档](https://docs.docker.com/compose/)
