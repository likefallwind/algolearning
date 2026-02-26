# Day 01: 项目结构与代码规范 🏗️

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
	ruff check src/ tests/
	mypy src/

format:  ## 代码格式化
	ruff format src/ tests/
	ruff check --fix src/ tests/

test:  ## 运行测试
	pytest tests/ -v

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

## 📝 作业要求

### 场景说明

你的同事写了一个 ML 小项目 `hello-ml`，功能代码能用，但工程一塌糊涂：
- **没有 `pyproject.toml`** — 不知道项目叫什么、依赖是啥
- **`Makefile` 只有空壳** — 命令没写，`make install` 跑不了
- **代码一堆 Lint 错误** — import 混乱、命名不规范、行太长
- **没有类型注解** — `mypy` 一跑全是报错

你的任务：**用今天学到的工具链知识，把这个项目修复到生产级标准。**

---

### 任务 1：编写 `pyproject.toml`（学以致用：项目配置）

打开 `pyproject.toml`，你会发现它几乎是空的，只有注释提示。你需要**从零填写**以下内容：

| 配置节 | 要求 |
|--------|------|
| `[project]` | name = `"hello-ml"`，version = `"0.1.0"`，requires-python = `">=3.11"`，dependencies 包含 `numpy>=1.24` 和 `scikit-learn>=1.3` |
| `[project.optional-dependencies]` | dev 组包含 `pytest>=7.0`、`ruff>=0.4`、`mypy>=1.0` |
| `[tool.ruff]` | line-length = 88，target-version = `"py311"` |
| `[tool.ruff.lint]` | select = `["E", "F", "I", "N", "W", "UP"]` |
| `[tool.ruff.lint.per-file-ignores]` | `"tests/*" = ["N803", "N806"]`（允许测试文件中 ML 惯例的大写变量名如 `X`, `X_train`） |
| `[tool.mypy]` | python_version = `"3.11"`，warn_return_any = true，warn_unused_configs = true，disallow_untyped_defs = true |
| `[[tool.mypy.overrides]]` | module = `"sklearn.*"`，ignore_missing_imports = true（sklearn 没有类型桩文件） |
| `[tool.pytest.ini_options]` | testpaths = `["tests"]` |

**验收**：`pip install -e ".[dev]"` 能成功安装项目及所有开发依赖。

---

### 任务 2：填写 `Makefile`（学以致用：命令统一管理）

打开 `Makefile`，每个 target 下面都是 `# TODO`。根据知识讲解中的示例，填写每个 target 对应的 shell 命令：

| Target | 命令功能 |
|--------|----------|
| `help` | 使用 `grep` + `awk` 解析 Makefile 中的 `##` 注释并输出帮助信息 |
| `install` | 使用 `pip install -e ".[dev]"` 安装项目 |
| `lint` | 先运行 `ruff check src/ tests/`，再运行 `mypy src/` |
| `format` | 先运行 `ruff format src/ tests/`，再运行 `ruff check --fix src/ tests/` |
| `test` | 运行 `pytest tests/ -v` |
| `clean` | 删除 `__pycache__`、`.mypy_cache`、`.pytest_cache`、`*.egg-info` 目录 |

**验收**：`make help` 能输出所有可用命令及说明。

---

### 任务 3：修复代码规范错误（学以致用：ruff）

`src/hello_ml/data.py` 和 `src/hello_ml/model.py` 中的**功能逻辑已经写好**，但故意埋了很多代码规范问题。

先运行 `ruff check src/` 看看有哪些违规，然后逐个修复：

**预埋的典型错误包括**：
- 未使用的 `import`（如 `import os`、`import sys`）
- `import` 顺序不符合规范（标准库/第三方/本地未分组）
- 变量名使用 `camelCase`（如 `dataSet`）而非 `snake_case`
- 单行过长（超过 88 字符）
- 其他 PEP 8 错误

> 💡 提示：可以先用 `ruff check --fix src/` 自动修一部分，再手动修命名问题。但建议先跑一遍 `ruff check src/` 看完所有错误，理解每种规则的含义后再修。

**验收**：`ruff check src/` 和 `ruff format --check src/` 均无报错。

---

### 任务 4：添加类型注解（学以致用：mypy + 类型系统）

修好 ruff 后，运行 `mypy src/`，你会发现一堆 `error: Function is missing a type annotation` 错误。

你需要为 `data.py` 和 `model.py` 中的**所有函数和方法**添加完整的类型注解。

**类型注解速查表**（可参考知识讲解中的示例）：

```python
# 函数参数和返回值
def func(name: str, count: int = 0) -> list[str]: ...

# numpy 数组
import numpy as np
def process(data: np.ndarray) -> np.ndarray: ...

# 字典
from typing import Any
def load() -> dict[str, Any]: ...

# 元组
def split() -> tuple[np.ndarray, np.ndarray]: ...

# 类方法返回自身
def fit(self, X: np.ndarray) -> "SimpleClassifier": ...

# 无返回值
def __init__(self) -> None: ...
```

**验收**：`mypy src/` 在 `disallow_untyped_defs = true` 设置下无报错。

---

### 任务 5：补全 `__init__.py` 并通过所有测试

完善 `src/hello_ml/__init__.py`，确保：
- 导出 `load_dataset`（从 `hello_ml.data` 导入）
- 导出 `SimpleClassifier`（从 `hello_ml.model` 导入）
- 定义 `__version__ = "0.1.0"`

**验收**：`make test` 所有测试通过。

---

## ✅ 最终验收

依次运行以下命令，**全部通过**即为完成今天的作业：

```bash
# 1. 安装项目和开发依赖（验证 pyproject.toml）
make install

# 2. 代码规范检查通过（验证 ruff + mypy）
make lint

# 3. 所有单元测试通过（验证功能正确性）
make test

# 4. 代码格式完全规范（验证 ruff format）
ruff format --check src/ tests/
```

---

## 🌟 扩展挑战（可选）

1. 在 `Makefile` 中添加一个 `all` target，一键执行 `lint + test`
2. 在 `pyproject.toml` 中为 `ruff` 添加更多规则（如 `"D"` — docstring 检查）
3. 为 `SimpleClassifier` 添加 `__repr__` 方法，让模型在打印时显示有意义的信息，并确保通过 mypy 检查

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
