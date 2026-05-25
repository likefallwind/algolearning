"""Day 01 测试 - 模块导出。"""

import hello_ml


class TestModuleExports:
    """测试模块导出。"""

    def test_version(self) -> None:
        """测试版本号。"""
        assert hasattr(hello_ml, "__version__")
        assert hello_ml.__version__ == "0.1.0"

    def test_load_dataset_export(self) -> None:
        """测试 load_dataset 可以从顶层导入。"""
        assert hasattr(hello_ml, "load_dataset")
        assert callable(hello_ml.load_dataset)

    def test_simple_classifier_export(self) -> None:
        """测试 SimpleClassifier 可以从顶层导入。"""
        assert hasattr(hello_ml, "SimpleClassifier")
        assert callable(hello_ml.SimpleClassifier)
