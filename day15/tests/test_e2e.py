"""Day 15 端到端测试。

综合项目的端到端集成测试。验证从数据处理到模型训练、评估、再到 API 服务的完整流水线。
这些测试用例目前是 TODO 骨架，学生需要在整合各天成果后逐步实现。

实现方向：
- test_data_pipeline: 调用 Day02 的数据管道模块，验证输出 DataFrame 非空且格式正确
- test_training_pipeline: 调用 Day05 的 Trainer 模块，验证训练后产出模型文件
- test_evaluation_pipeline: 调用 Day06 的 MetricsCalculator，验证评估指标合理
- test_api_health: 使用 FastAPI TestClient 测试 Day09 的 /health 接口
- test_api_prediction: 使用 TestClient 测试 /predict 接口的完整请求-响应流程
"""

import pytest


class TestEndToEnd:
    """端到端流水线测试。

    验证完整的 数据处理 → 训练 → 评估 → 服务 流程。
    每个测试对应流水线中的一个阶段。
    """

    def test_data_pipeline(self) -> None:
        """测试数据处理流程。
        目标：调用数据处理模块，验证输出 DataFrame 非空、列名正确、无缺失值。"""
        # TODO: 调用数据处理模块，验证产出数据格式正确
        pass

    def test_training_pipeline(self) -> None:
        """测试训练流程。
        目标：使用 Trainer 训练模型，验证 fit 返回训练历史、模型能正常 predict。"""
        # TODO: 调用训练模块，验证模型文件生成
        pass

    def test_evaluation_pipeline(self) -> None:
        """测试评估流程。
        目标：使用 MetricsCalculator 评估模型，验证 accuracy 在合理范围（如 > 0.7）。"""
        # TODO: 调用评估模块，验证指标合理
        pass

    def test_api_health(self) -> None:
        """测试 API 健康检查。
        目标：使用 TestClient 发送 GET /health，验证返回 200 且包含 status 字段。"""
        # TODO: 启动 TestClient，测试 /health
        pass

    def test_api_prediction(self) -> None:
        """测试 API 预测接口。
        目标：使用 TestClient 发送 POST /predict，验证返回 200 且包含 prediction 字段。"""
        # TODO: 启动 TestClient，测试 /predict
        pass
