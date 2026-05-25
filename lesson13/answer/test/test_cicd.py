"""Day 13 测试 - CI/CD 质量门控。

测试 evaluate_gate.py 中的 evaluate_model 函数。
该函数训练模型并交叉验证，判断精度是否达到指定阈值。
使用 Iris 数据集（RandomForest 通常能达到 ~95% 精度）。
"""

import pytest


class TestQualityGate:
    """测试质量门控函数在不同阈值下的通过/拒绝行为。"""

    def test_evaluate_model_passes(self) -> None:
        """阈值 0.70：Iris + RandomForest 精度通常 >90%，应轻松通过。"""
        from scripts.evaluate_gate import evaluate_model
        result = evaluate_model(threshold=0.70)
        assert result["passed"] is True
        assert result["accuracy"] > 0.70

    def test_evaluate_model_fails_high_threshold(self) -> None:
        """阈值 0.999：几乎不可能达到 99.9% 精度，应判定为失败。"""
        from scripts.evaluate_gate import evaluate_model
        result = evaluate_model(threshold=0.999)
        assert result["passed"] is False

    def test_result_has_required_keys(self) -> None:
        """返回字典必须包含 'accuracy' 和 'passed' 两个键。"""
        from scripts.evaluate_gate import evaluate_model
        result = evaluate_model(threshold=0.85)
        assert "accuracy" in result
        assert "passed" in result
