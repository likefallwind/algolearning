"""Day 01 测试 - 工具链配置验证。"""

import tomllib
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent


class TestPyprojectToml:
    """测试 pyproject.toml 是否被正确编写。"""

    def setup_method(self) -> None:
        """读取 pyproject.toml。"""
        toml_path = PROJECT_ROOT / "pyproject.toml"
        assert toml_path.exists(), "pyproject.toml 文件不存在！"
        with open(toml_path, "rb") as f:
            self.config = tomllib.load(f)

    def test_project_name(self) -> None:
        """测试项目名称。"""
        assert "project" in self.config, "缺少 [project] 配置节"
        assert self.config["project"]["name"] == "hello-ml"

    def test_project_version(self) -> None:
        """测试项目版本。"""
        assert self.config["project"]["version"] == "0.1.0"

    def test_requires_python(self) -> None:
        """测试 Python 版本要求。"""
        assert "requires-python" in self.config["project"]
        assert "3.11" in self.config["project"]["requires-python"]

    def test_dependencies(self) -> None:
        """测试运行时依赖。"""
        deps = self.config["project"].get("dependencies", [])
        dep_names = [d.split(">")[0].split("=")[0].strip().lower() for d in deps]
        assert "numpy" in dep_names, "dependencies 中缺少 numpy"
        assert "scikit-learn" in dep_names, "dependencies 中缺少 scikit-learn"

    def test_dev_dependencies(self) -> None:
        """测试开发依赖。"""
        optional = self.config["project"].get("optional-dependencies", {})
        assert "dev" in optional, "缺少 [project.optional-dependencies] dev 组"
        dev_deps = [
            d.split(">")[0].split("=")[0].strip().lower() for d in optional["dev"]
        ]
        assert "pytest" in dev_deps, "dev 依赖中缺少 pytest"
        assert "ruff" in dev_deps, "dev 依赖中缺少 ruff"
        assert "mypy" in dev_deps, "dev 依赖中缺少 mypy"

    def test_ruff_config(self) -> None:
        """测试 ruff 配置。"""
        tool = self.config.get("tool", {})
        assert "ruff" in tool, "缺少 [tool.ruff] 配置"
        assert tool["ruff"].get("line-length") == 88

    def test_mypy_config(self) -> None:
        """测试 mypy 配置。"""
        tool = self.config.get("tool", {})
        assert "mypy" in tool, "缺少 [tool.mypy] 配置"
        assert tool["mypy"].get("disallow_untyped_defs") is True

    def test_pytest_config(self) -> None:
        """测试 pytest 配置。"""
        tool = self.config.get("tool", {})
        assert "pytest" in tool, "缺少 [tool.pytest] 配置"
        ini = tool["pytest"].get("ini_options", {})
        assert "tests" in ini.get("testpaths", [])


class TestMakefile:
    """测试 Makefile 是否包含关键 target。"""

    def setup_method(self) -> None:
        """读取 Makefile。"""
        makefile_path = PROJECT_ROOT / "Makefile"
        assert makefile_path.exists(), "Makefile 文件不存在！"
        self.content = makefile_path.read_text()

    def test_has_install_target(self) -> None:
        """测试 install target 存在且包含 pip install。"""
        assert "install:" in self.content
        assert "pip install" in self.content

    def test_has_lint_target(self) -> None:
        """测试 lint target 存在且包含 ruff 和 mypy。"""
        assert "lint:" in self.content
        assert "ruff check" in self.content
        assert "mypy" in self.content

    def test_has_test_target(self) -> None:
        """测试 test target 存在且包含 pytest。"""
        assert "test:" in self.content
        assert "pytest" in self.content

    def test_has_format_target(self) -> None:
        """测试 format target 存在且包含 ruff format。"""
        assert "format:" in self.content
        assert "ruff format" in self.content

    def test_has_clean_target(self) -> None:
        """测试 clean target 存在。"""
        assert "clean:" in self.content
