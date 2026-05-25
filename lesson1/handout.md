# 第 1 节：项目结构与代码规范

## 学习目标

能搭建一个符合现代 Python 工程习惯的机器学习项目骨架，并用自动化命令验证质量。 本节讲义的目标不是罗列所有工具细节，而是帮助你在开始项目之前理解关键概念、工程取舍和容易踩坑的地方。

## 进入项目前要先理解什么

### 1. pyproject.toml 与依赖声明

把项目元数据、依赖和工具配置集中到 `pyproject.toml`。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 2. Makefile 统一开发命令

用 `make install/lint/test` 降低协作成本。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

### 3. ruff/mypy 与类型注解

用类型注解把算法代码的输入输出边界写清楚。

在本节项目中，你需要把这个概念落实到具体文件和可运行命令中。阅读代码时先看输入输出边界，再看核心逻辑，最后用测试确认行为是否稳定。

**实践检查：**
- 这个概念对应的代码是否有明确入口？
- 失败时是否能通过测试、日志或错误信息定位？
- 后续课节复用它时，是否需要重新改写大量代码？

## 项目路标

本节项目是：修复 hello-ml 项目的工程结构、代码规范和类型注解，让它达到可测试、可维护的基础标准。

建议按下面的顺序推进：

1. 先阅读 `project.md` 中的验收标准，明确最终要通过哪些命令或测试。
2. 再阅读 `src/`、配置文件和 `test/`，用测试反推需要实现的行为。
3. 完成一个小任务就运行一次相关测试，避免把多个错误叠在一起。
4. 卡住时再对照 `answer/`，优先看接口形状和测试断言，不要直接复制整份实现。

## 易错点

- 只关注模型能跑，忽略项目结构和可复现安装。
- 把格式化、静态检查和测试当成手工步骤，而不是统一命令。

## 本节工程要点速记

- 把项目元数据、依赖和工具配置集中到 `pyproject.toml`。
- 用 `make install/lint/test` 降低协作成本。
- 用类型注解把算法代码的输入输出边界写清楚。

## 原讲义整理与扩展

下面保留并整理了原课程讲义内容，作为本节详细学习材料。

## 🎯 学习目标

今天你将学会如何搭建一个**生产级** Python ML 项目的骨架。一个好的项目结构是所有后续工程化工作的基础。

完成今天的作业后，你将掌握：
- 使用 `pyproject.toml` 管理项目元数据和依赖
- 使用 `Makefile` 统一项目构建命令
- 使用 `ruff` 进行代码检查和格式化
- 使用 `mypy` 进行静态类型检查
- 编写带类型注解的 Python 代码

---

## 📚 知识讲解

### 1. 为什么需要项目结构规范？

在算法研究中，我们经常在 Jupyter Notebook 里写完代码就结束了。但在工程化的场景下，代码需要：

- **可维护**：别人（或几个月后的你）能看懂
- **可测试**：每个模块可以独立测试
- **可复现**：任何人拿到代码都能跑通
- **可部署**：代码可以打包发布

### 2. `pyproject.toml` — 现代 Python 项目的标准配置

`pyproject.toml` 是 Python 社区推荐的项目配置文件（PEP 518/621），替代了传统的 `setup.py` + `requirements.txt` 方式。

```toml
[project]
name = "hello-ml"
version = "0.1.0"
description = "A well-structured ML project"
requires-python = ">=3.11"
dependencies = [
    "numpy>=1.24",
    "scikit-learn>=1.3",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "ruff>=0.4",
    "mypy>=1.0",
]

[tool.ruff]
line-length = 88
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP"]

[tool.mypy]
python_version = "3.11"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

**关键要点**：
- `dependencies`：运行时依赖
- `project.optional-dependencies.dev`：开发时依赖（测试、检查工具）
- `[tool.ruff]`：ruff 配置，统一代码风格
- `[tool.mypy]`：mypy 配置，`disallow_untyped_defs = true` 要求所有函数有类型注解

### 3. `Makefile` — 命令的统一入口

Makefile 不只是 C 语言的工具！它是统一项目命令的最佳实践：

```makefile
.PHONY: install lint format test run clean

install:  ## 安装依赖
	pip install -e ".[dev]"

lint:  ## 代码检查
	ruff check src/ test/
	mypy src/

format:  ## 代码格式化
	ruff format src/ test/
	ruff check --fix src/ test/

test:  ## 运行测试
	pytest test/ -v

clean:  ## 清理缓存
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
```

**为什么用 Makefile？**
- 新人只需 `make install && make test` 即可上手
- CI/CD 流水线可以直接调用 `make lint && make test`
- 统一团队的开发流程

### 4. `ruff` — 极速 Python Linter

`ruff` 是用 Rust 编写的 Python linter，速度极快，集成了多种检查规则：

```bash
# 检查代码问题
ruff check src/

# 自动修复
ruff check --fix src/

# 格式化代码（类似 black）
ruff format src/
```

常用规则集：
- `E`：PEP 8 错误
- `F`：Pyflakes（未使用变量等）
- `I`：import 排序（isort）
- `N`：命名规范
- `UP`：Python 版本升级建议

### 5. 类型注解 — 让代码自文档化

```python
# ❌ 没有类型注解
def preprocess(data, threshold):
    result = []
    for item in data:
        if item > threshold:
            result.append(item)
    return result

# ✅ 有类型注解
def preprocess(data: list[float], threshold: float) -> list[float]:
    """过滤低于阈值的数据点。"""
    result: list[float] = []
    for item in data:
        if item > threshold:
            result.append(item)
    return result
```

**类型注解的好处**：
- IDE 自动补全更智能
- `mypy` 能在运行前发现类型错误
- 代码即文档，新人一看就懂

---

## 📖 补充阅读

### `pyproject.toml` 是什么？

在 Python 历史上，项目配置经历了几个阶段：
1. **`setup.py` 时代**（2000s）：用 Python 脚本定义项目元数据，灵活但混乱
2. **`setup.cfg` 时代**（2010s）：声明式配置，但仍需 `setup.py` 配合
3. **`pyproject.toml` 时代**（2020s+）：PEP 518/621 推出的统一标准

`pyproject.toml` 的优势在于**一个文件管所有工具**——项目元数据、依赖、ruff、mypy、pytest 的配置全部集中在这里，不再需要 `setup.py` + `setup.cfg` + `requirements.txt` + `.flake8` + `mypy.ini` 等一大堆配置文件。

推荐阅读：
- [PEP 518 – 指定构建系统的最小需求](https://peps.python.org/pep-0518/) — 了解 pyproject.toml 的起源
- [PEP 621 – 在 pyproject.toml 中存储项目元数据](https://peps.python.org/pep-0621/) — 了解 `[project]` 表的设计

### 虚拟环境与 `pip install -e`

- `pip install -e ".[dev]"` 中的 `-e` 是 **editable install（可编辑安装）**，代码改动立即生效，无需重新安装
- `.` 表示当前目录，`[dev]` 表示同时安装 `optional-dependencies.dev` 中的包
- 建议始终在虚拟环境中操作：`python -m venv .venv && source .venv/bin/activate`

推荐阅读：
- [Python 虚拟环境教程](https://docs.python.org/3/tutorial/venv.html)
- [pip install 详解](https://pip.pypa.io/en/stable/cli/pip_install/)

### Linting 的哲学

Linting 不只是"让代码好看"，它是**团队协作的基础设施**：
- **消除无意义的代码评审**：格式问题让工具来管，人只关注逻辑
- **降低认知负担**：统一风格减少阅读代码时的心理切换
- **提前发现 Bug**：未使用的变量、错误的 import 等

传统上需要多个工具（black + isort + flake8 + pylint），ruff 将它们统一为一个工具，且速度快 10-100 倍。

推荐阅读：
- [Ruff 为什么这么快？](https://docs.astral.sh/ruff/faq/#how-does-ruffs-linter-compare-to-flake8) — 了解 Rust 加速的秘密
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html) — 业界最知名的 Python 代码规范

### Python 类型系统的演进

Python 的类型注解从 3.5 引入以来不断进化：
- **3.5**：`typing.List[int]` — 需要从 typing 导入
- **3.9**：`list[int]` — 内置类型直接用
- **3.10**：`X | Y` — 取代 `Union[X, Y]`
- **3.12**：`type` 语句 — 类型别名更优雅

推荐阅读：
- [typing 模块文档](https://docs.python.org/3/library/typing.html) — 完整的类型注解参考
- [mypy 备忘录](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html) — 常用类型注解速查

---

## 📖 参考资源

- [PEP 621 – 项目元数据标准](https://peps.python.org/pep-0621/)
- [Ruff 文档](https://docs.astral.sh/ruff/)
- [Mypy 文档](https://mypy.readthedocs.io/)
- [Python 类型注解教程](https://docs.python.org/3/library/typing.html)
- [Makefile 教程](https://makefiletutorial.com/)
