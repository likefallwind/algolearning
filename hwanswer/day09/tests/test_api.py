"""Day 09 测试 - API 集成测试。

使用 FastAPI 的 TestClient 对 ML 推理 API 进行集成测试，
验证健康检查、单个预测和批量预测三个接口的正确性。
TestClient 不需要真正启动服务器，在进程内模拟 HTTP 请求。
"""

import pytest
from fastapi.testclient import TestClient

from serving.app import app

# 创建测试客户端，所有测试共享同一个 client 实例
client = TestClient(app)


class TestHealthEndpoint:
    """测试 GET /health 健康检查接口。"""

    def test_health_returns_200(self) -> None:
        """健康检查应返回 HTTP 200 状态码，表示服务正常。"""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_response_format(self) -> None:
        """响应 JSON 中应包含 'status' 字段。"""
        response = client.get("/health")
        data = response.json()
        assert "status" in data


class TestPredictEndpoint:
    """测试 POST /predict 单个预测接口。"""

    def test_predict_valid_input(self) -> None:
        """使用有效的 Iris 特征（4 维向量）请求预测，应返回 200。"""
        response = client.post(
            "/predict",
            json={"features": [5.1, 3.5, 1.4, 0.2]},
        )
        assert response.status_code == 200

    def test_predict_returns_prediction(self) -> None:
        """预测响应中应包含 'prediction' 字段。"""
        response = client.post(
            "/predict",
            json={"features": [5.1, 3.5, 1.4, 0.2]},
        )
        data = response.json()
        assert "prediction" in data


class TestBatchPredictEndpoint:
    """测试 POST /predict/batch 批量预测接口。"""

    def test_batch_predict(self) -> None:
        """发送 2 个样本的批量请求，应返回 200 且 predictions 列表长度为 2。"""
        response = client.post(
            "/predict/batch",
            json={
                "instances": [
                    [5.1, 3.5, 1.4, 0.2],
                    [6.2, 2.9, 4.3, 1.3],
                ]
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "predictions" in data
        assert len(data["predictions"]) == 2
