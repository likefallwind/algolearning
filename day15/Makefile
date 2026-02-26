.PHONY: install lint format test clean help data train evaluate serve all
help: ## 显示帮助
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
install: ## 安装依赖
	pip install -e ".[dev]"
lint: ## 代码检查
	ruff check src/ tests/
	mypy src/
format: ## 格式化
	ruff format src/ tests/
test: ## 运行测试
	pytest tests/ -v
data: ## 数据处理
	python -m pipeline.data
train: ## 模型训练
	python -m pipeline.train
evaluate: ## 模型评估
	python -m pipeline.evaluate
serve: ## 启动服务
	uvicorn pipeline.app:app --host 0.0.0.0 --port 8000
all: data train evaluate serve ## 一键运行全部流程
clean: ## 清理
	find . -type d -name __pycache__ -exec rm -rf {} +
