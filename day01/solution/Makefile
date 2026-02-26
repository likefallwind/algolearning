.PHONY: install lint format test run clean help

help: ## 显示帮助信息
	@echo "Day 01: 项目结构与代码规范"
	@echo "=========================="
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## 安装依赖
	pip install -e ".[dev]"

lint: ## 代码检查（ruff + mypy）
	ruff check src/ tests/
	mypy src/

format: ## 代码格式化
	ruff format src/ tests/
	ruff check --fix src/ tests/

test: ## 运行测试
	pytest tests/ -v

run: ## 运行示例
	python -m hello_ml

clean: ## 清理缓存文件
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
