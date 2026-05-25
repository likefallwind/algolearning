.PHONY: install lint format test clean help

help: ## 显示帮助
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## 安装依赖
	pip install -e ".[dev]"

lint: ## 代码检查
	ruff check src/ test/
	mypy src/

format: ## 格式化
	ruff format src/ test/
	ruff check --fix src/ test/

test: ## 运行测试
	pytest test/ -v

clean: ## 清理
	find . -type d -name __pycache__ -exec rm -rf {} +
