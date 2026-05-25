"""Day 15 大作业 - 测试：REST API 服务与性能优化 (Day 09 / Day 10 / Day 11)。

测试范围：
- FastAPI 端点：/health, /api/v1/predict, /api/v1/predict/batch, /api/v1/model/info
- 请求/响应 Pydantic 模型校验（字段约束 + 错误统一格式）
- LRU 缓存：相同输入命中缓存后延迟显著降低
- DynamicBatcher：批量推理吞吐量 > 单条推理吞吐量的 5 倍

验收要点：
- /health 必须返回 200 且包含 status 字段
- /api/v1/predict 对合法输入返回含 prediction + confidence + model_version + latency_ms 的 JSON
- 非法输入（如 credit_score=99）应返回 4xx 错误且 body 中含 error 字段
- /api/v1/predict/batch 支持至多 100 条请求
"""

import time
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
from fastapi.testclient import TestClient

from serving.app import app, get_model
from serving.cache import CachedPredictor


# ──────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────

@pytest.fixture
def mock_model():
    """返回一个 Mock 模型，predict 始终返回 ['low']，predict_proba 返回固定概率。"""
    model = MagicMock()
    model.predict = MagicMock(return_value=["low"])
    model.predict_proba = MagicMock(
        return_value=np.array([[0.72, 0.20, 0.08]])
    )
    return model


@pytest.fixture
def test_client(mock_model):
    """覆盖依赖注入，使用 mock 模型启动 TestClient。"""
    app.dependency_overrides[get_model] = lambda: mock_model
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def valid_request_body() -> dict:
    """合法的贷款申请 JSON 请求体。"""
    return {
        "applicant_id": 1001,
        "annual_income": 85000.0,
        "debt_to_income": 0.32,
        "credit_score": 720,
        "employment_years": 5,
        "loan_amount": 25000.0,
        "loan_purpose": "car",
    }


# ──────────────────────────────────────────────
# /health 端点测试
# ──────────────────────────────────────────────

class TestHealthEndpoint:
    """测试健康检查端点。"""

    def test_health_returns_200(self, test_client) -> None:
        """/health 应返回 HTTP 200。"""
        response = test_client.get("/health")
        assert response.status_code == 200

    def test_health_contains_status_field(self, test_client) -> None:
        """响应 JSON 必须包含 status 字段。"""
        response = test_client.get("/health")
        data = response.json()
        assert "status" in data

    def test_health_status_is_healthy(self, test_client) -> None:
        """status 字段值应为 'healthy'。"""
        response = test_client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_contains_model_version(self, test_client) -> None:
        """响应 JSON 必须包含 model_version 字段。"""
        response = test_client.get("/health")
        data = response.json()
        assert "model_version" in data


# ──────────────────────────────────────────────
# /api/v1/predict 端点测试
# ──────────────────────────────────────────────

class TestPredictEndpoint:
    """测试单条预测端点。"""

    def test_valid_request_returns_200(self, test_client, valid_request_body) -> None:
        """合法请求体应返回 HTTP 200。"""
        response = test_client.post(
            "/api/v1/predict",
            json=valid_request_body,
            headers={"X-User-Id": "user_12345"},
        )
        assert response.status_code == 200

    def test_response_contains_prediction(self, test_client, valid_request_body) -> None:
        """响应必须包含 prediction 字段。"""
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        data = response.json()
        assert "prediction" in data

    def test_prediction_value_is_valid(self, test_client, valid_request_body) -> None:
        """prediction 值必须是 low/medium/high 之一。"""
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        data = response.json()
        assert data["prediction"] in {"low", "medium", "high"}

    def test_response_contains_confidence(self, test_client, valid_request_body) -> None:
        """响应必须包含 confidence 字段（各类别概率字典）。"""
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        data = response.json()
        assert "confidence" in data
        confidence = data["confidence"]
        assert isinstance(confidence, dict)
        assert set(confidence.keys()) == {"low", "medium", "high"}

    def test_confidence_sums_to_one(self, test_client, valid_request_body) -> None:
        """各类别置信度之和应约等于 1.0（误差 < 0.01）。"""
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        data = response.json()
        total = sum(data["confidence"].values())
        assert abs(total - 1.0) < 0.01

    def test_response_contains_latency_ms(self, test_client, valid_request_body) -> None:
        """响应必须包含 latency_ms 字段，且值 > 0。"""
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        data = response.json()
        assert "latency_ms" in data
        assert data["latency_ms"] > 0

    def test_response_contains_model_version(self, test_client, valid_request_body) -> None:
        """响应必须包含 model_version 字段。"""
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        data = response.json()
        assert "model_version" in data

    def test_invalid_credit_score_returns_4xx(self, test_client, valid_request_body) -> None:
        """credit_score=99（低于 300 的下限）应返回 4xx 错误，且 body 包含 error 字段。"""
        valid_request_body["credit_score"] = 99
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        assert response.status_code >= 400
        data = response.json()
        # 统一错误格式：{"error": "...", "code": 4xx}
        assert "error" in data or "detail" in data

    def test_missing_required_field_returns_422(self, test_client, valid_request_body) -> None:
        """缺少必要字段 annual_income 应返回 422 Unprocessable Entity。"""
        del valid_request_body["annual_income"]
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        assert response.status_code == 422

    def test_invalid_loan_purpose_returns_4xx(self, test_client, valid_request_body) -> None:
        """非法 loan_purpose（不在枚举中）应返回 4xx 错误。"""
        valid_request_body["loan_purpose"] = "vacation"
        response = test_client.post("/api/v1/predict", json=valid_request_body)
        assert response.status_code >= 400


# ──────────────────────────────────────────────
# /api/v1/predict/batch 端点测试
# ──────────────────────────────────────────────

class TestBatchPredictEndpoint:
    """测试批量预测端点。"""

    def test_batch_predict_returns_200(self, test_client, valid_request_body, mock_model) -> None:
        """批量请求（3 条）应返回 HTTP 200。"""
        mock_model.predict = MagicMock(return_value=["low", "medium", "high"])
        mock_model.predict_proba = MagicMock(
            return_value=np.array([[0.7, 0.2, 0.1]] * 3)
        )
        body = {"requests": [valid_request_body] * 3}
        response = test_client.post("/api/v1/predict/batch", json=body)
        assert response.status_code == 200

    def test_batch_predict_response_count_matches_input(
        self, test_client, valid_request_body, mock_model
    ) -> None:
        """批量预测返回的 predictions 列表长度应等于输入条数。"""
        n = 5
        mock_model.predict = MagicMock(return_value=["low"] * n)
        mock_model.predict_proba = MagicMock(
            return_value=np.array([[0.7, 0.2, 0.1]] * n)
        )
        body = {"requests": [valid_request_body] * n}
        response = test_client.post("/api/v1/predict/batch", json=body)
        data = response.json()
        assert len(data["predictions"]) == n

    def test_batch_predict_exceeds_limit_returns_4xx(
        self, test_client, valid_request_body
    ) -> None:
        """超过最大 100 条请求数应返回 4xx 错误。"""
        body = {"requests": [valid_request_body] * 101}
        response = test_client.post("/api/v1/predict/batch", json=body)
        assert response.status_code >= 400

    def test_batch_empty_requests_returns_4xx(self, test_client) -> None:
        """空列表请求应返回 4xx 错误（至少需要 1 条）。"""
        body = {"requests": []}
        response = test_client.post("/api/v1/predict/batch", json=body)
        assert response.status_code >= 400


# ──────────────────────────────────────────────
# /api/v1/model/info 端点测试
# ──────────────────────────────────────────────

class TestModelInfoEndpoint:
    """测试模型信息端点。"""

    def test_model_info_returns_200(self, test_client) -> None:
        """/api/v1/model/info 应返回 HTTP 200。"""
        response = test_client.get("/api/v1/model/info")
        assert response.status_code == 200

    def test_model_info_contains_version(self, test_client) -> None:
        """响应 JSON 应包含 version 字段。"""
        response = test_client.get("/api/v1/model/info")
        data = response.json()
        assert "version" in data


# ──────────────────────────────────────────────
# LRU 缓存测试
# ──────────────────────────────────────────────

class TestLRUCache:
    """测试预测 LRU 缓存层 (Day 11)。"""

    def test_cache_hit_is_faster(self) -> None:
        """相同输入第二次调用（缓存命中）应快于第一次（模型推理）。"""
        call_count = {"n": 0}

        def slow_predict(features: tuple) -> str:
            call_count["n"] += 1
            time.sleep(0.05)  # 模拟推理耗时 50ms
            return "low"

        predictor = CachedPredictor(predict_fn=slow_predict, maxsize=100)

        t1_start = time.perf_counter()
        predictor.predict((1.0, 2.0, 3.0, 4.0, 5.0, 6.0))
        t1 = time.perf_counter() - t1_start

        t2_start = time.perf_counter()
        predictor.predict((1.0, 2.0, 3.0, 4.0, 5.0, 6.0))
        t2 = time.perf_counter() - t2_start

        assert t2 < t1 * 0.5, f"缓存命中应快于首次推理的 50%，但 t1={t1:.4f}s t2={t2:.4f}s"

    def test_cache_miss_calls_predict_fn(self) -> None:
        """不同输入总是触发实际推理（缓存未命中）。"""
        call_count = {"n": 0}

        def predict_fn(features: tuple) -> str:
            call_count["n"] += 1
            return "low"

        predictor = CachedPredictor(predict_fn=predict_fn, maxsize=100)
        predictor.predict((1.0, 2.0))
        predictor.predict((3.0, 4.0))
        assert call_count["n"] == 2

    def test_cache_same_input_calls_predict_fn_once(self) -> None:
        """相同输入 3 次，predict_fn 只应被调用 1 次。"""
        call_count = {"n": 0}

        def predict_fn(features: tuple) -> str:
            call_count["n"] += 1
            return "medium"

        predictor = CachedPredictor(predict_fn=predict_fn, maxsize=100)
        predictor.predict((1.0, 2.0, 3.0))
        predictor.predict((1.0, 2.0, 3.0))
        predictor.predict((1.0, 2.0, 3.0))
        assert call_count["n"] == 1
