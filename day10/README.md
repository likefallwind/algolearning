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
---

## 📖 补充阅读

### 容器镜像优化技巧

ML 模型的 Docker 镜像很容易膨胀到好几 GB。优化技巧：
- **多阶段构建**：构建阶段安装编译依赖，运行阶段只拷贝产物
- **选择合适基础镜像**：`python:3.11-slim`（~150MB）vs `python:3.11`（~1GB）
- **合并 RUN 指令**：减少镜像层数
- **使用 `.dockerignore`**：排除 `.git`、`__pycache__`、`data/` 等
- **清理 pip 缓存**：`pip install --no-cache-dir`

推荐阅读：
- [Docker 多阶段构建](https://docs.docker.com/build/building/multi-stage/) — 官方指南
- [distroless 镜像](https://github.com/GoogleContainerTools/distroless) — Google 的最小化容器镜像

### 从 Docker 到 Kubernetes

Docker 解决了"单机环境一致性"的问题，但生产中还需要：
- **水平扩缩容**：根据流量自动增减实例
- **滚动更新**：零停机部署新版本
- **健康检查**：自动重启不健康的容器
- **资源限制**：CPU/GPU/内存 quota

这些都是 Kubernetes 的核心能力。

推荐阅读：
- [Kubernetes 入门](https://kubernetes.io/docs/tutorials/) — 官方教程
- [KServe](https://kserve.github.io/website/) — Kubernetes 上的 ML 模型服务框架
- [Seldon Core](https://docs.seldon.io/projects/seldon-core/en/latest/) — 另一个 K8s ML 部署方案

### 容器安全

生产环境中的容器安全要点：
- **不以 root 运行**：使用 `USER nonroot`
- **扫描漏洞**：使用 `trivy` 或 `snyk` 扫描镜像
- **签名验证**：确保镜像来源可信

推荐阅读：
- [Docker 安全最佳实践](https://docs.docker.com/develop/security-best-practices/) — 官方安全指南

---

## 📖 参考资源

- [Dockerfile 最佳实践](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
- [Docker Compose 文档](https://docs.docker.com/compose/)
