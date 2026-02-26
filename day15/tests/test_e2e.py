"""Day 15 端到端测试。"""

import pytest


class TestEndToEnd:
    """端到端流水线测试。

    验证完整的 数据处理 → 训练 → 评估 → 服务 流程。
    """

    def test_data_pipeline(self) -> None:
        """测试数据处理流程。"""
        # TODO: 调用数据处理模块，验证产出数据格式正确
        pass

    def test_training_pipeline(self) -> None:
        """测试训练流程。"""
        # TODO: 调用训练模块，验证模型文件生成
        pass

    def test_evaluation_pipeline(self) -> None:
        """测试评估流程。"""
        # TODO: 调用评估模块，验证指标合理
        pass

    def test_api_health(self) -> None:
        """测试 API 健康检查。"""
        # TODO: 启动 TestClient，测试 /health
        pass

    def test_api_prediction(self) -> None:
        """测试 API 预测接口。"""
        # TODO: 启动 TestClient，测试 /predict
        pass
