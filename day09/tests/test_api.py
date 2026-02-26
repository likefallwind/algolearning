"""Day 09 测试 - API 集成测试。"""

import pytest
from fastapi.testclient import TestClient

from serving.app import app

client = TestClient(app)


class TestHealthEndpoint:
    def test_health_returns_200(self) -> None:
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_response_format(self) -> None:
        response = client.get("/health")
        data = response.json()
        assert "status" in data


class TestPredictEndpoint:
    def test_predict_valid_input(self) -> None:
        response = client.post(
            "/predict",
            json={"features": [5.1, 3.5, 1.4, 0.2]},
        )
        assert response.status_code == 200

    def test_predict_returns_prediction(self) -> None:
        response = client.post(
            "/predict",
            json={"features": [5.1, 3.5, 1.4, 0.2]},
        )
        data = response.json()
        assert "prediction" in data


class TestBatchPredictEndpoint:
    def test_batch_predict(self) -> None:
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
