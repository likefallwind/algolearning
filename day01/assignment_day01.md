# Day 01: 项目结构与代码规范 🏗️

![Day01 Assignment](assets/day01_assignment.png)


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

