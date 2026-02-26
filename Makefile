.PHONY: test-all lint-all help

DAYS := day01 day02 day03 day04 day05 day06 day07 day08 day09 day10 day11 day12 day13 day14 day15

help: ## 显示帮助信息
	@echo "算法工程化实战训练营"
	@echo "===================="
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

test-all: ## 运行所有作业的测试
	@for day in $(DAYS); do \
		if [ -d $$day ] && [ -f $$day/Makefile ]; then \
			echo "\n========== Testing $$day =========="; \
			$(MAKE) -C $$day test || true; \
		fi \
	done

lint-all: ## 运行所有作业的代码检查
	@for day in $(DAYS); do \
		if [ -d $$day ] && [ -f $$day/Makefile ]; then \
			echo "\n========== Linting $$day =========="; \
			$(MAKE) -C $$day lint || true; \
		fi \
	done
