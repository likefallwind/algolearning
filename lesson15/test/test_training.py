"""Day 15 大作业 - 测试：训练流水线 (Day 05) + 模型评估 (Day 06) + 超参优化 (Day 07)。

测试范围：
- Trainer + EarlyStopping + ModelCheckpoint 回调系统
- MetricsCalculator：多分类指标计算正确性
- CrossValidator：K-fold 封装
- ReportGenerator：报告文件生成
- HyperparamOptimizer：Optuna study 基本运行

验收要点：
- EarlyStopping 在指标不再提升时必须设置 trainer._should_stop = True
- ModelCheckpoint 必须在最优轮次生成文件
- MetricsCalculator 的所有指标值在 [0, 1] 范围内
- CrossValidator 返回 cv_folds 条折叠结果
"""

import os
import tempfile

import numpy as np
import pytest
from sklearn.datasets import make_classification
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

from evaluation.evaluator import CrossValidator, MetricsCalculator, ReportGenerator
from training.trainer import EarlyStopping, ModelCheckpoint, Trainer
from training.optimizer import HyperparamOptimizer


# ──────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────

@pytest.fixture
def classification_data():
    """生成三分类数据集，模拟 low/medium/high 风险。"""
    X, y = make_classification(
        n_samples=300,
        n_features=6,
        n_informative=4,
        n_classes=3,
        n_clusters_per_class=1,
        random_state=42,
    )
    return train_test_split(X, y, test_size=0.3, random_state=42)


@pytest.fixture
def simple_model():
    """快速训练的 LogisticRegression，用于回调测试。"""
    return LogisticRegression(max_iter=200, random_state=42)


# ──────────────────────────────────────────────
# EarlyStopping 测试
# ──────────────────────────────────────────────

class TestEarlyStopping:
    """测试 EarlyStopping 回调的触发逻辑。"""

    def test_stops_when_no_improvement(self) -> None:
        """连续 patience 轮 F1 无提升，_should_stop 应被设为 True。"""
        callback = EarlyStopping(monitor="f1_macro", patience=3)

        class FakeTrainer:
            _should_stop = False

        trainer = FakeTrainer()
        callback.trainer = trainer

        # 模拟 F1 先提升后停滞
        callback.on_epoch_end(0, train_loss=0.5, val_metrics={"f1_macro": 0.80})
        callback.on_epoch_end(1, train_loss=0.4, val_metrics={"f1_macro": 0.82})
        # 接下来连续 3 轮不提升
        callback.on_epoch_end(2, train_loss=0.4, val_metrics={"f1_macro": 0.81})
        callback.on_epoch_end(3, train_loss=0.4, val_metrics={"f1_macro": 0.81})
        callback.on_epoch_end(4, train_loss=0.4, val_metrics={"f1_macro": 0.80})

        assert trainer._should_stop is True

    def test_does_not_stop_when_improving(self) -> None:
        """F1 每轮都在提升，_should_stop 不应被设为 True。"""
        callback = EarlyStopping(monitor="f1_macro", patience=3)

        class FakeTrainer:
            _should_stop = False

        trainer = FakeTrainer()
        callback.trainer = trainer

        for i, score in enumerate([0.70, 0.75, 0.80, 0.85]):
            callback.on_epoch_end(i, train_loss=0.5 - i * 0.05, val_metrics={"f1_macro": score})

        assert trainer._should_stop is False

    def test_stores_best_metric(self) -> None:
        """EarlyStopping 应记录历史最佳指标值。"""
        callback = EarlyStopping(monitor="f1_macro", patience=5)

        class FakeTrainer:
            _should_stop = False

        callback.trainer = FakeTrainer()
        callback.on_epoch_end(0, train_loss=0.5, val_metrics={"f1_macro": 0.70})
        callback.on_epoch_end(1, train_loss=0.4, val_metrics={"f1_macro": 0.85})
        callback.on_epoch_end(2, train_loss=0.4, val_metrics={"f1_macro": 0.80})

        assert callback.best_score_ == pytest.approx(0.85, abs=1e-4)


# ──────────────────────────────────────────────
# ModelCheckpoint 测试
# ──────────────────────────────────────────────

class TestModelCheckpoint:
    """测试 ModelCheckpoint 回调的文件保存逻辑。"""

    def test_saves_best_model_file(self, simple_model, classification_data) -> None:
        """当验证 F1 创历史新高时，必须在 checkpoint 目录生成文件。"""
        X_train, X_test, y_train, y_test = classification_data
        simple_model.fit(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            callback = ModelCheckpoint(
                monitor="f1_macro",
                save_dir=tmpdir,
                model_ref=simple_model,
            )

            class FakeTrainer:
                _should_stop = False

            callback.trainer = FakeTrainer()
            # 第一轮：f1=0.70（新高），应保存
            callback.on_epoch_end(0, train_loss=0.5, val_metrics={"f1_macro": 0.70})
            files_after_first = os.listdir(tmpdir)
            assert len(files_after_first) == 1
            assert files_after_first[0].startswith("checkpoint_epoch0")

    def test_saves_only_when_improved(self, simple_model, classification_data) -> None:
        """F1 未创新高时不保存文件，文件数量不增加。"""
        X_train, X_test, y_train, y_test = classification_data
        simple_model.fit(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            callback = ModelCheckpoint(
                monitor="f1_macro",
                save_dir=tmpdir,
                model_ref=simple_model,
            )

            class FakeTrainer:
                _should_stop = False

            callback.trainer = FakeTrainer()
            callback.on_epoch_end(0, train_loss=0.5, val_metrics={"f1_macro": 0.80})
            callback.on_epoch_end(1, train_loss=0.4, val_metrics={"f1_macro": 0.75})  # 未提升
            callback.on_epoch_end(2, train_loss=0.4, val_metrics={"f1_macro": 0.78})  # 未提升

            files = os.listdir(tmpdir)
            # 只有第 0 轮保存了
            assert len(files) == 1

    def test_checkpoint_filename_format(self, simple_model, classification_data) -> None:
        """checkpoint 文件名必须符合格式：checkpoint_epoch{n}_f1{score:.4f}.joblib。"""
        X_train, _, y_train, _ = classification_data
        simple_model.fit(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            callback = ModelCheckpoint(
                monitor="f1_macro",
                save_dir=tmpdir,
                model_ref=simple_model,
            )

            class FakeTrainer:
                _should_stop = False

            callback.trainer = FakeTrainer()
            callback.on_epoch_end(0, train_loss=0.5, val_metrics={"f1_macro": 0.8765})

            files = os.listdir(tmpdir)
            assert len(files) == 1
            filename = files[0]
            assert "epoch0" in filename
            assert "f10.8765" in filename
            assert filename.endswith(".joblib")


# ──────────────────────────────────────────────
# MetricsCalculator 测试
# ──────────────────────────────────────────────

class TestMetricsCalculator:
    """测试多分类指标计算的正确性。"""

    @pytest.fixture
    def perfect_predictions(self):
        """完美预测（y_true == y_pred）。"""
        y_true = np.array([0, 1, 2, 0, 1, 2])
        y_pred = np.array([0, 1, 2, 0, 1, 2])
        y_proba = np.eye(3)[[0, 1, 2, 0, 1, 2]]  # one-hot
        return y_true, y_pred, y_proba

    @pytest.fixture
    def random_predictions(self):
        """随机预测（三分类）。"""
        np.random.seed(42)
        y_true = np.random.randint(0, 3, 100)
        y_pred = np.random.randint(0, 3, 100)
        y_proba = np.random.dirichlet(np.ones(3), size=100)
        return y_true, y_pred, y_proba

    def test_perfect_accuracy(self, perfect_predictions) -> None:
        """完美预测的 accuracy 应为 1.0。"""
        y_true, y_pred, y_proba = perfect_predictions
        calc = MetricsCalculator()
        metrics = calc.compute_all(y_true, y_pred, y_proba)
        assert metrics["accuracy"] == pytest.approx(1.0)

    def test_metrics_keys_present(self, random_predictions) -> None:
        """compute_all 的返回字典必须包含所有必要指标键。"""
        y_true, y_pred, y_proba = random_predictions
        calc = MetricsCalculator()
        metrics = calc.compute_all(y_true, y_pred, y_proba)
        required_keys = {"accuracy", "precision_macro", "recall_macro", "f1_macro", "auc_roc"}
        assert required_keys.issubset(set(metrics.keys()))

    def test_metrics_in_valid_range(self, random_predictions) -> None:
        """所有指标值必须在 [0, 1] 范围内。"""
        y_true, y_pred, y_proba = random_predictions
        calc = MetricsCalculator()
        metrics = calc.compute_all(y_true, y_pred, y_proba)
        for key, value in metrics.items():
            assert 0.0 <= value <= 1.0, f"{key} = {value} 超出 [0, 1] 范围"

    def test_f1_macro_type(self, random_predictions) -> None:
        """f1_macro 应为 Python float 或 numpy float，不应为数组。"""
        y_true, y_pred, y_proba = random_predictions
        calc = MetricsCalculator()
        metrics = calc.compute_all(y_true, y_pred, y_proba)
        assert isinstance(metrics["f1_macro"], (float, np.floating))


# ──────────────────────────────────────────────
# CrossValidator 测试
# ──────────────────────────────────────────────

class TestCrossValidator:
    """测试 K-fold 交叉验证封装。"""

    def test_returns_correct_number_of_folds(self, classification_data) -> None:
        """5-fold CV 应返回 5 条折叠结果。"""
        X_train, _, y_train, _ = classification_data
        model = LogisticRegression(max_iter=200, random_state=42)
        validator = CrossValidator(cv_folds=5, random_state=42)
        results = validator.validate(model, X_train, y_train)
        assert len(results["fold_scores"]) == 5

    def test_mean_std_keys_present(self, classification_data) -> None:
        """结果字典应包含 mean 和 std 键。"""
        X_train, _, y_train, _ = classification_data
        model = LogisticRegression(max_iter=200, random_state=42)
        validator = CrossValidator(cv_folds=3, random_state=42)
        results = validator.validate(model, X_train, y_train)
        assert "mean_f1" in results
        assert "std_f1" in results

    def test_mean_f1_in_valid_range(self, classification_data) -> None:
        """3-fold CV 的平均 F1 应在 [0, 1] 范围内。"""
        X_train, _, y_train, _ = classification_data
        model = LogisticRegression(max_iter=200, random_state=42)
        validator = CrossValidator(cv_folds=3, random_state=42)
        results = validator.validate(model, X_train, y_train)
        assert 0.0 <= results["mean_f1"] <= 1.0

    def test_reproducible_with_same_seed(self, classification_data) -> None:
        """相同 random_state 下，两次 CV 的 fold_scores 必须完全一致。"""
        X_train, _, y_train, _ = classification_data
        model1 = LogisticRegression(max_iter=200, random_state=42)
        model2 = LogisticRegression(max_iter=200, random_state=42)
        validator = CrossValidator(cv_folds=3, random_state=42)
        r1 = validator.validate(model1, X_train, y_train)
        r2 = validator.validate(model2, X_train, y_train)
        np.testing.assert_array_almost_equal(r1["fold_scores"], r2["fold_scores"])


# ──────────────────────────────────────────────
# ReportGenerator 测试
# ──────────────────────────────────────────────

class TestReportGenerator:
    """测试评估报告自动生成。"""

    def test_generates_markdown_file(self, classification_data) -> None:
        """generate() 应在指定目录生成一个 .md 文件。"""
        X_train, X_test, y_train, y_test = classification_data
        model = LogisticRegression(max_iter=200, random_state=42)
        model.fit(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = ReportGenerator(report_dir=tmpdir)
            generator.generate(model, X_test, y_test)
            md_files = [f for f in os.listdir(tmpdir) if f.endswith(".md")]
            assert len(md_files) >= 1

    def test_report_contains_metrics(self, classification_data) -> None:
        """生成的 Markdown 报告应包含 accuracy 和 f1 字样。"""
        X_train, X_test, y_train, y_test = classification_data
        model = LogisticRegression(max_iter=200, random_state=42)
        model.fit(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = ReportGenerator(report_dir=tmpdir)
            generator.generate(model, X_test, y_test)
            md_files = [f for f in os.listdir(tmpdir) if f.endswith(".md")]
            report_path = os.path.join(tmpdir, md_files[0])
            content = open(report_path).read().lower()
            assert "accuracy" in content
            assert "f1" in content

    def test_generates_confusion_matrix_image(self, classification_data) -> None:
        """generate() 应在 report_dir 下生成混淆矩阵图片（.png）。"""
        X_train, X_test, y_train, y_test = classification_data
        model = LogisticRegression(max_iter=200, random_state=42)
        model.fit(X_train, y_train)

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = ReportGenerator(report_dir=tmpdir)
            generator.generate(model, X_test, y_test)
            png_files = [f for f in os.listdir(tmpdir) if f.endswith(".png")]
            assert len(png_files) >= 1


# ──────────────────────────────────────────────
# HyperparamOptimizer 测试（轻量 smoke test）
# ──────────────────────────────────────────────

class TestHyperparamOptimizer:
    """测试 Optuna 超参优化器的基本运行（smoke test）。"""

    def test_optimize_returns_best_params(self, classification_data) -> None:
        """optimize() 完成 3 次 trial 后应返回包含搜索参数的字典。"""
        X_train, _, y_train, _ = classification_data
        optimizer = HyperparamOptimizer(n_trials=3, random_state=42)
        best_params = optimizer.optimize(X_train, y_train)
        assert isinstance(best_params, dict)
        required_params = {"n_estimators", "max_depth", "learning_rate", "subsample"}
        assert required_params.issubset(set(best_params.keys()))

    def test_best_params_in_valid_range(self, classification_data) -> None:
        """最优参数值应在定义的搜索空间范围内。"""
        X_train, _, y_train, _ = classification_data
        optimizer = HyperparamOptimizer(n_trials=3, random_state=42)
        best_params = optimizer.optimize(X_train, y_train)
        assert 50 <= best_params["n_estimators"] <= 500
        assert 3 <= best_params["max_depth"] <= 15
        assert 1e-4 <= best_params["learning_rate"] <= 1e-1
        assert 0.5 <= best_params["subsample"] <= 1.0

    def test_study_has_correct_direction(self) -> None:
        """Optuna study 的优化方向应为 maximize（最大化 F1）。"""
        optimizer = HyperparamOptimizer(n_trials=1, random_state=42)
        assert optimizer.direction == "maximize"
