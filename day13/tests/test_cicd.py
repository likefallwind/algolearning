"""Day 13 测试 - CI/CD 质量门控。"""

import pytest


class TestQualityGate:
    def test_evaluate_model_passes(self) -> None:
        from scripts.evaluate_gate import evaluate_model
        result = evaluate_model(threshold=0.70)
        assert result["passed"] is True
        assert result["accuracy"] > 0.70

    def test_evaluate_model_fails_high_threshold(self) -> None:
        from scripts.evaluate_gate import evaluate_model
        result = evaluate_model(threshold=0.999)
        assert result["passed"] is False

    def test_result_has_required_keys(self) -> None:
        from scripts.evaluate_gate import evaluate_model
        result = evaluate_model(threshold=0.85)
        assert "accuracy" in result
        assert "passed" in result
