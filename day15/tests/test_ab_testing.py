"""Day 15 大作业 - 测试：A/B Testing 框架 (Day 14)。

测试范围：
- ABRouter：基于用户 ID 哈希的稳定路由（同一用户始终落在同一组）
- ABRouter：动态更新流量权重（config-driven，不重启服务）
- ExperimentAnalyzer：收集实验结果（collect）、统计显著性检验（is_significant）
- ExperimentAnalyzer：实验报告生成（get_report）
- FastAPI 端点：/api/v1/experiment/report

验收要点：
- 同一 user_id 的路由结果必须完全一致（haHash 稳定性）
- 对照组 60% vs 实验组 70%（各 1000 样本）差异应通过卡方检验
- 对照组 50% vs 实验组 50.5%（各 1000 样本）差异不显著
- get_report() 返回各组的样本量、转化率和 p-value
"""

from unittest.mock import MagicMock

import numpy as np
import pytest
from fastapi.testclient import TestClient

from ab_testing.router import ABRouter, ExperimentAnalyzer
from serving.app import app, get_model


# ──────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────

@pytest.fixture
def two_model_router() -> ABRouter:
    """创建含两个模型（v1/v2）、50/50 权重的路由器。"""
    model_v1 = MagicMock()
    model_v1.predict = MagicMock(return_value=["low"])
    model_v2 = MagicMock()
    model_v2.predict = MagicMock(return_value=["medium"])
    return ABRouter(
        models={"v1": model_v1, "v2": model_v2},
        weights={"v1": 0.5, "v2": 0.5},
        experiment_salt="test_salt_2025",
    )


@pytest.fixture
def test_client_with_ab():
    """使用 Mock 模型和 ABRouter 启动 TestClient。"""
    mock_model = MagicMock()
    mock_model.predict = MagicMock(return_value=["low"])
    mock_model.predict_proba = MagicMock(
        return_value=np.array([[0.72, 0.20, 0.08]])
    )
    app.dependency_overrides[get_model] = lambda: mock_model
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


# ──────────────────────────────────────────────
# ABRouter 稳定路由测试（哈希稳定性）
# ──────────────────────────────────────────────

class TestABRouterStability:
    """测试基于 user_id 哈希的稳定路由。"""

    def test_same_user_always_same_model(self, two_model_router: ABRouter) -> None:
        """同一 user_id 路由 10 次，每次必须分配到相同的模型版本。"""
        results = set()
        for _ in range(10):
            model_name, _ = two_model_router.route(user_id="user_abc_123")
            results.add(model_name)
        assert len(results) == 1, \
            f"同一 user_id 应始终路由到同一个模型，但得到了 {results}"

    def test_different_users_can_get_different_models(
        self, two_model_router: ABRouter
    ) -> None:
        """不同 user_id 应分布在两个模型上（大样本下，两组各应有分配）。"""
        assigned_models = set()
        for i in range(200):
            model_name, _ = two_model_router.route(user_id=f"user_{i:04d}")
            assigned_models.add(model_name)
        assert len(assigned_models) == 2, \
            "200 个不同用户中，应至少有一个用户被分配到 v2"

    def test_hash_routing_distribution_roughly_50_50(
        self, two_model_router: ABRouter
    ) -> None:
        """50/50 权重下，2000 个用户中 v1 的比例应在 40%-60% 之间。"""
        counts = {"v1": 0, "v2": 0}
        for i in range(2000):
            model_name, _ = two_model_router.route(user_id=f"user_{i:05d}")
            counts[model_name] += 1
        ratio_v1 = counts["v1"] / 2000
        assert 0.40 <= ratio_v1 <= 0.60, \
            f"v1 的路由比例为 {ratio_v1:.2%}，超出 40%-60% 范围"

    def test_no_user_id_falls_back_to_random(
        self, two_model_router: ABRouter
    ) -> None:
        """未提供 user_id 时，路由应随机选择（仍能正常返回结果，不抛出异常）。"""
        model_name, model = two_model_router.route(user_id=None)
        assert model_name in {"v1", "v2"}


# ──────────────────────────────────────────────
# ABRouter 动态权重更新测试
# ──────────────────────────────────────────────

class TestABRouterWeightUpdate:
    """测试动态更新流量权重（不重启服务）。"""

    def test_update_to_100_percent_v1(self, two_model_router: ABRouter) -> None:
        """将权重更新为 v1=100%，之后所有请求必须路由到 v1。"""
        two_model_router.update_weights({"v1": 1.0, "v2": 0.0})
        results = set()
        for i in range(50):
            model_name, _ = two_model_router.route(user_id=f"user_{i}")
            results.add(model_name)
        assert results == {"v1"}, f"权重 v1=100% 时应只路由到 v1，但得到 {results}"

    def test_update_to_100_percent_v2(self, two_model_router: ABRouter) -> None:
        """将权重更新为 v2=100%，之后所有请求必须路由到 v2。"""
        two_model_router.update_weights({"v1": 0.0, "v2": 1.0})
        results = set()
        for i in range(50):
            model_name, _ = two_model_router.route(user_id=f"user_{i}")
            results.add(model_name)
        assert results == {"v2"}, f"权重 v2=100% 时应只路由到 v2，但得到 {results}"

    def test_update_weights_takes_effect_immediately(
        self, two_model_router: ABRouter
    ) -> None:
        """更新权重后，下一条请求立即使用新权重（无需重启）。"""
        # 先将所有流量给 v1
        two_model_router.update_weights({"v1": 1.0, "v2": 0.0})
        name1, _ = two_model_router.route(user_id="test_user_instant")
        assert name1 == "v1"

        # 立即切换到全流量给 v2
        two_model_router.update_weights({"v1": 0.0, "v2": 1.0})
        name2, _ = two_model_router.route(user_id="test_user_instant")
        assert name2 == "v2"


# ──────────────────────────────────────────────
# ExperimentAnalyzer 测试
# ──────────────────────────────────────────────

class TestExperimentAnalyzer:
    """测试实验结果收集和统计显著性分析。"""

    def test_collect_accumulates_results(self) -> None:
        """collect() 应累积实验数据，各组的样本量应等于调用次数。"""
        analyzer = ExperimentAnalyzer()
        for _ in range(10):
            analyzer.collect(model_version="v1", outcome=True)
        for _ in range(8):
            analyzer.collect(model_version="v2", outcome=False)
        report = analyzer.get_report()
        assert report["v1"]["total"] == 10
        assert report["v2"]["total"] == 8

    def test_significant_difference_detected(self) -> None:
        """对照组 60% vs 实验组 70% 成功率（各 1000 样本），应通过显著性检验。"""
        analyzer = ExperimentAnalyzer()
        for _ in range(600):
            analyzer.collect(model_version="v1", outcome=True)
        for _ in range(400):
            analyzer.collect(model_version="v1", outcome=False)
        for _ in range(700):
            analyzer.collect(model_version="v2", outcome=True)
        for _ in range(300):
            analyzer.collect(model_version="v2", outcome=False)

        result = analyzer.is_significant(control="v1", treatment="v2", alpha=0.05)
        assert result["is_significant"] is True

    def test_no_significant_difference(self) -> None:
        """对照组 50% vs 实验组 50.5% 成功率（各 1000 样本），差异微小不显著。"""
        analyzer = ExperimentAnalyzer()
        for _ in range(500):
            analyzer.collect(model_version="v1", outcome=True)
        for _ in range(500):
            analyzer.collect(model_version="v1", outcome=False)
        for _ in range(505):
            analyzer.collect(model_version="v2", outcome=True)
        for _ in range(495):
            analyzer.collect(model_version="v2", outcome=False)

        result = analyzer.is_significant(control="v1", treatment="v2", alpha=0.05)
        assert result["is_significant"] is False

    def test_get_report_contains_required_fields(self) -> None:
        """get_report() 的每个版本字典必须包含 total / success_rate / p_value 字段。"""
        analyzer = ExperimentAnalyzer()
        for _ in range(50):
            analyzer.collect(model_version="v1", outcome=True)
        for _ in range(50):
            analyzer.collect(model_version="v1", outcome=False)
        for _ in range(60):
            analyzer.collect(model_version="v2", outcome=True)
        for _ in range(40):
            analyzer.collect(model_version="v2", outcome=False)

        report = analyzer.get_report()
        for version in ["v1", "v2"]:
            assert "total" in report[version]
            assert "success_rate" in report[version]
        # report 级别应包含 p_value
        assert "p_value" in report

    def test_success_rate_calculation(self) -> None:
        """收集 70 次 True / 30 次 False，成功率应为 0.70 (±0.01)。"""
        analyzer = ExperimentAnalyzer()
        for _ in range(70):
            analyzer.collect(model_version="v1", outcome=True)
        for _ in range(30):
            analyzer.collect(model_version="v1", outcome=False)
        report = analyzer.get_report()
        assert abs(report["v1"]["success_rate"] - 0.70) < 0.01

    def test_pvalue_in_valid_range(self) -> None:
        """get_report() 返回的 p_value 应在 [0, 1] 范围内。"""
        analyzer = ExperimentAnalyzer()
        for _ in range(100):
            analyzer.collect(model_version="v1", outcome=True)
        for _ in range(100):
            analyzer.collect(model_version="v2", outcome=False)
        report = analyzer.get_report()
        assert 0.0 <= report["p_value"] <= 1.0

    def test_insufficient_data_raises_or_returns_none(self) -> None:
        """样本量过少（< 30）时，is_significant 应返回 is_significant=False 或抛出警告。"""
        analyzer = ExperimentAnalyzer()
        for _ in range(5):
            analyzer.collect(model_version="v1", outcome=True)
        for _ in range(5):
            analyzer.collect(model_version="v2", outcome=True)
        # 不要求抛出异常，但结果应明确（is_significant=False 或包含 warning 字段）
        result = analyzer.is_significant(control="v1", treatment="v2")
        assert "is_significant" in result


# ──────────────────────────────────────────────
# /api/v1/experiment/report 端点测试
# ──────────────────────────────────────────────

class TestExperimentReportEndpoint:
    """测试实验报告 API 端点。"""

    def test_experiment_report_returns_200(self, test_client_with_ab) -> None:
        """/api/v1/experiment/report 应返回 HTTP 200。"""
        response = test_client_with_ab.get("/api/v1/experiment/report")
        assert response.status_code == 200

    def test_experiment_report_contains_versions(self, test_client_with_ab) -> None:
        """实验报告响应 JSON 应包含至少一个模型版本的统计数据。"""
        response = test_client_with_ab.get("/api/v1/experiment/report")
        data = response.json()
        # 至少有一个键不是元数据（应该包含模型版本键）
        assert len(data) >= 1

    def test_predict_with_user_id_header(
        self, test_client_with_ab, 
    ) -> None:
        """携带 X-User-Id 请求头时，预测接口应正常返回 200。"""
        body = {
            "applicant_id": 1001,
            "annual_income": 85000.0,
            "debt_to_income": 0.32,
            "credit_score": 720,
            "employment_years": 5,
            "loan_amount": 25000.0,
            "loan_purpose": "car",
        }
        response = test_client_with_ab.post(
            "/api/v1/predict",
            json=body,
            headers={"X-User-Id": "user_stable_001"},
        )
        assert response.status_code == 200

    def test_same_user_id_returns_same_model_version(
        self, test_client_with_ab,
    ) -> None:
        """同一 X-User-Id 的多次预测，响应中的 model_version 应完全一致。"""
        body = {
            "applicant_id": 1001,
            "annual_income": 85000.0,
            "debt_to_income": 0.32,
            "credit_score": 720,
            "employment_years": 5,
            "loan_amount": 25000.0,
            "loan_purpose": "car",
        }
        versions = set()
        for _ in range(5):
            response = test_client_with_ab.post(
                "/api/v1/predict",
                json=body,
                headers={"X-User-Id": "stable_user_xyz"},
            )
            assert response.status_code == 200
            versions.add(response.json().get("model_version"))
        assert len(versions) == 1, \
            f"同一用户应始终被路由到同一模型版本，但得到了多个版本: {versions}"
