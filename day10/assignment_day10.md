# Day 10: Docker 容器化 🐳

![Day10 Assignment](assets/day10_assignment.png)


## 📝 作业要求

### 场景说明

模型 API 已经能在本地运行了，但如何保证"在你的机器上能跑"也能在生产环境上跑？答案是 Docker 容器化。今天你将学习 Dockerfile 多阶段构建、Docker Compose 编排和 .dockerignore 配置，将 Day09 的 API 服务容器化部署。

---

### 任务 1：`Dockerfile` — 多阶段构建

编写 Dockerfile，使用多阶段构建减小镜像体积：

```dockerfile
# ===== 构建阶段 =====
FROM python:3.11-slim AS builder
WORKDIR /app
COPY pyproject.toml .
# 安装依赖（仅在构建阶段，利用 Docker 缓存加速后续构建）
RUN pip install --no-cache-dir .

# ===== 运行阶段 =====
FROM python:3.11-slim AS runtime
WORKDIR /app
# 从构建阶段复制已安装的 Python 包
COPY --from=builder /usr/local/lib/python3.11 /usr/local/lib/python3.11
COPY --from=builder /usr/local/bin /usr/local/bin
# 复制源代码
COPY src/ ./src/
EXPOSE 8000
CMD ["uvicorn", "serving.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

> 💡 **关键指令说明**：
>
> | 指令 | 作用 |
> |------|------|
> | `FROM ... AS builder` | 定义构建阶段，安装依赖 |
> | `FROM ... AS runtime` | 定义运行阶段，只含运行时需要的文件 |
> | `COPY --from=builder` | 从构建阶段复制产物到运行阶段 |
> | `--no-cache-dir` | 不缓存 pip 下载包，减小镜像体积 |
> | `EXPOSE 8000` | 声明容器监听端口（文档用途） |

---

### 任务 2：`docker-compose.yml` — 本地开发编排

```yaml
version: "3.8"
services:
  api:
    build: .
    ports:
      - "8000:8000"          # 宿主机:容器 端口映射
    volumes:
      - ./models:/app/models # 挂载模型目录（开发时方便更新模型）
    environment:
      - MODEL_PATH=/app/models/model.joblib
```

> 💡 **提示**：
> - `ports` 将容器内的 8000 端口映射到宿主机
> - `volumes` 挂载本地目录到容器，修改模型不需要重新构建镜像
> - `environment` 传入环境变量供应用读取

---

### 任务 3：`docker-compose.test.yml` — 测试环境编排

创建单独的测试 compose 文件，用于在容器内运行测试：

```yaml
version: "3.8"
services:
  test:
    build: .
    command: pytest tests/ -v   # 覆盖默认启动命令，改为运行测试
```

---

### 任务 4：`.dockerignore` — 排除不需要的文件

```
.git
__pycache__
*.pyc
.mypy_cache
.pytest_cache
*.egg-info
.venv
data/
models/
*.md
```

> 💡 **提示**：`.dockerignore` 的作用类似 `.gitignore`，可以加速构建并减小构建上下文体积。

---

## ✅ 最终验收

```bash
# 1. 构建镜像
docker build -t ml-api .

# 2. 启动服务
docker-compose up -d

# 3. 验证健康检查
curl http://localhost:8000/health

# 4. 容器内运行测试（可选）
docker-compose -f docker-compose.test.yml up

# 5. 停止服务
docker-compose down
```

---

## 🌟 扩展挑战（可选）

1. 添加 `USER nonroot` 指令，以非 root 用户运行容器（安全最佳实践）
2. 使用 `HEALTHCHECK` 指令添加容器级别的健康检查
3. 优化镜像大小，使最终镜像小于 500MB
