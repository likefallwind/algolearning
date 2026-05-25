# 第 10 节：Docker 容器化

## 学习目标

能用容器固定运行环境，并让服务在本地和部署环境中保持一致。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. Dockerfile 分层构建

镜像构建要利用依赖层缓存，减少重复安装成本。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. Docker Compose 本地编排

Compose 适合把服务、测试依赖和监控依赖组织在一起。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. 容器化测试环境

容器内测试可以暴露本机环境无法发现的问题。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：编写 Dockerfile 与 Compose 配置，把模型服务打包成可启动、可测试的容器应用。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 把源码复制放在依赖安装之前，导致每次改代码都重新安装依赖。
- 镜像里包含缓存、虚拟环境或无关大文件。

## 本节工程要点速记

- 镜像构建要利用依赖层缓存，减少重复安装成本。
- Compose 适合把服务、测试依赖和监控依赖组织在一起。
- 容器内测试可以暴露本机环境无法发现的问题。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

## 🎯 学习目标

掌握使用 Docker 容器化 ML 服务，学习 Dockerfile 最佳实践、多阶段构建和 Docker Compose 编排。

---

## 📚 知识讲解

### 1. 什么是 Docker 以及为什么要用？

**什么是 Docker？**

Docker 是一个开源的容器化平台。它允许开发者将应用程序及其所有的依赖（代码、运行时、系统工具、库等）打包到一个标准化的单元中，这个单元被称为**容器（Container）**。容器使得应用能够在任何支持 Docker 的环境中获得完全一致的运行表现，彻底摆脱了底层操作系统的环境限制。

**为什么要用 Docker？**

- **环境一致性**：消除 "在我机器上能跑" 的问题
- **隔离性**：不同服务不互相影响
- **可移植性**：开发/测试/生产使用相同镜像
- **快速扩缩容**：配合 K8s 可弹性伸缩

### 2. 什么是 Dockerfile、基本语法与最佳实践

**什么是 Dockerfile？**

Dockerfile 是一个包含了用于构建 Docker 镜像指令的纯文本文件。你可以将其视为制作镜像的“构建说明书”。Docker 引擎会逐行读取 Dockerfile 中的每一条指令，自动化地完成镜像构建过程。

**常见的基本语法：**

- `FROM`：指定构建镜像的基础镜像（通常是第一条非注释指令），如 `FROM python:3.11-slim`。
- `WORKDIR`：设置容器内的工作目录，后续的 `RUN`、`COPY`、`CMD` 等指令都会默认在此目录下执行。
- `COPY` 或 `ADD`：将宿主机（你的电脑）上的文件或目录复制到容器的文件系统内部。
- `RUN`：在构建镜像的过程中执行 shell 命令（例如 `RUN pip install -r requirements.txt`），每次执行通常会新建一个镜像层。
- `CMD`：指定容器启动运行时的默认命令（例如启动 Web 服务 `CMD ["uvicorn", "app:app"]`）。
- `EXPOSE`：声明容器在运行时监听的端口，主要起向使用者文档说明的作用，不自动暴露端口。
- `ENV`：在容器内部设置环境变量。

**多阶段构建与最佳实践示例：**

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

### 3. Docker Compose 编排是什么意思

**什么是容器编排（Orchestration）？**

在真实的开发和生产环境中，一个完整的应用往往由多个独立的服务组成（比如 API 服务、系统数据库、缓存服务等）。**编排**指的是如何集中定义、配置协调和管理这多个容器的生命周期，使它们能够互相通信且作为一个整体系统协同运行。

**Docker Compose 是什么？**

Docker Compose 是 Docker 官方提供的一个用于定义和运行多容器 Docker 应用的工具。它允许你通过一个 YAML 文件（如 `docker-compose.yml`）来统一声明应用中包含的各类服务配置（包括镜像、卷挂载、端口映射、网络和环境变量等）。配置好之后，只需要执行简单的命令（如 `docker compose up`），即可一次性创建并启动整个服务集群。

**Docker Compose 编排文件示例：**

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
