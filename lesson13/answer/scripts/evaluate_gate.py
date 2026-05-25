"""质量门控脚本。"""

from __future__ import annotations

from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score


def evaluate_model(threshold: float = 0.85) -> dict[str, object]:
    """训练模型并评估是否达到质量门控标准。

    Returns:
        {"accuracy": float, "passed": bool}
    """
    x, y = load_iris(return_X_y=True)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    scores = cross_val_score(model, x, y, cv=5)
    accuracy = float(scores.mean())
    passed = accuracy >= threshold

    return {"accuracy": accuracy, "passed": passed}


if __name__ == "__main__":
    import json
    import sys

    result = evaluate_model()
    print(json.dumps(result, indent=2))
    if not result["passed"]:
        sys.exit(1)
