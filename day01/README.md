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

### 任务：搭建标准 ML 项目骨架

你需要完成 `src/hello_ml/` 目录下的代码，使项目通过所有检查和测试。

#### 1. 完善 `src/hello_ml/data.py`

实现以下函数（需带类型注解）：

```python
def load_dataset(name: str) -> dict[str, Any]:
    """加载内置数据集。
    
    支持的数据集: "iris", "wine", "digits"
    
    返回包含以下 key 的字典:
    - "data": numpy array, 特征矩阵
    - "target": numpy array, 标签
    - "feature_names": list[str], 特征名列表
    - "n_samples": int, 样本数量
    - "n_features": int, 特征数量
    
    如果 name 不在支持列表中，抛出 ValueError。
    """
```

```python
def split_dataset(
    data: np.ndarray,
    target: np.ndarray,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """将数据集分割为训练集和测试集。
    
    返回: (X_train, X_test, y_train, y_test)
    
    如果 test_size 不在 (0, 1) 范围内，抛出 ValueError。
    """
```

```python
def get_dataset_summary(dataset: dict[str, Any]) -> str:
    """生成数据集摘要信息的字符串。
    
    格式示例:
    "Dataset: 150 samples, 4 features, 3 classes"
    """
```

#### 2. 完善 `src/hello_ml/model.py`

实现以下类（需带类型注解）：

```python
class SimpleClassifier:
    """封装 sklearn 分类器的简单包装类。"""
    
    def __init__(self, model_type: str = "logistic_regression", **kwargs: Any) -> None:
        """初始化分类器。
        
        支持的 model_type: "logistic_regression", "random_forest", "svm"
        不支持的类型抛出 ValueError。
        """
    
    def fit(self, X: np.ndarray, y: np.ndarray) -> "SimpleClassifier":
        """训练模型。返回 self 以支持链式调用。"""
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测。如果模型未训练，抛出 RuntimeError。"""
    
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        """计算准确率。如果模型未训练，抛出 RuntimeError。"""
```

#### 3. 完善 `src/hello_ml/__init__.py`

导出 `load_dataset`, `SimpleClassifier` 和版本号 `__version__ = "0.1.0"`。

---

## ✅ 验收标准

运行以下命令，全部通过即为完成：

```bash
# 1. 安装依赖
make install

# 2. 代码格式检查通过
make lint

# 3. 所有测试通过
make test

# 4. 查看格式是否正确（无输出即为通过）
make format
```

---

## 🌟 扩展挑战（可选）

1. 为 `SimpleClassifier` 添加 `get_params()` 方法，返回模型的超参数字典
2. 添加 `__repr__` 方法，让模型在打印时显示有意义的信息
3. 在 `data.py` 中添加数据标准化功能

---

## 📖 参考资源

- [PEP 621 – 项目元数据标准](https://peps.python.org/pep-0621/)
- [Ruff 文档](https://docs.astral.sh/ruff/)
- [Mypy 文档](https://mypy.readthedocs.io/)
- [Python 类型注解教程](https://docs.python.org/3/library/typing.html)
- [Makefile 教程](https://makefiletutorial.com/)
