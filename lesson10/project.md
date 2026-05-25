# 第 10 节项目：Docker 容器化

## 你将学到什么

通过这个项目，你将亲手体验 Dockerfile 分层构建、Docker Compose 本地编排、容器化测试环境 在真实算法工程任务中的应用。

## 环境准备

- 运行环境：Python 3.11+；涉及服务或容器的课节需要 Docker。
- 安装依赖：进入本节目录后优先执行 `make install`；如果没有该目标，则根据 `pyproject.toml` 或项目说明安装依赖。
- 验证方式：优先运行 `make test`；如果本节没有 Makefile，则运行 `pytest test/ -v`。
- API Key / 账号：默认不需要外部 API Key；如扩展挑战接入云服务，再按服务要求配置。

## 背景介绍

编写 Dockerfile 与 Compose 配置，把模型服务打包成可启动、可测试的容器应用。 这个项目延续本课程“用项目理解工程化”的原则：你不是只补几行代码，而是在练习如何把算法能力变成可维护、可测试、可交付的工程模块。

## 任务分解

### Task 1：阅读脚手架和测试
**目标：** 找出 `src/`、配置文件和 `test/` 中已经给出的接口与行为约束。
**提示：** 先运行一次测试，记录失败信息，再回到代码中定位 TODO 或缺失逻辑。

### Task 2：实现核心工程逻辑
**目标：** 围绕本节核心知识点补全项目代码或配置。
**提示：** 每次只实现一个小行为，并用最相关的测试验证。

### Task 3：完善质量检查
**目标：** 让本节项目通过格式、静态检查和单元测试。
**提示：** 优先使用 `make lint`、`make test` 或项目文档中的验收命令。

### Task 4：对照参考实现复盘
**目标：** 完成后再阅读 `answer/`，比较你的实现与参考实现的接口、边界处理和测试覆盖。
**提示：** 重点看设计差异，不要只看代码行数是否一致。

## 参考实现

完整参考实现放在本节 `answer/` 目录。建议先独立完成，再打开参考实现对照。

## 验收标准

- [ ] 能在本节目录内完成依赖安装或环境准备。
- [ ] 能通过本节 `project.md` 下方原始任务中的核心验收命令。
- [ ] 能说明本节 2-3 个核心知识点分别落在哪些代码或配置中。
- [ ] 能根据测试失败信息定位并修复问题。

## 挑战任务（选做）

- 为关键函数补充更严格的边界测试。
- 为项目增加一条真实工程中常见的错误输入，并给出清晰错误信息。
- 用 README 或注释记录一次你认为重要的工程取舍。

## 原项目任务说明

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
    command: pytest test/ -v   # 覆盖默认启动命令，改为运行测试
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
