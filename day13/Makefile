.PHONY: install lint format test clean help quality-gate
help: ## 显示帮助
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
install: ## 安装依赖
	pip install -e ".[dev]"
lint: ## 代码检查
	ruff check src/ tests/ scripts/
	mypy src/
format: ## 格式化
	ruff format src/ tests/ scripts/
test: ## 运行测试
	pytest tests/ -v
quality-gate: ## 模型质量门控
	python scripts/evaluate_gate.py
clean: ## 清理
	find . -type d -name __pycache__ -exec rm -rf {} +
