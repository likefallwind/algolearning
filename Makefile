.PHONY: test-all lint-all help

LESSONS := lesson1 lesson2 lesson3 lesson4 lesson5 lesson6 lesson7 lesson8 lesson9 lesson10 lesson11 lesson12 lesson13 lesson14 lesson15

help: ## 显示帮助信息
	@echo "算法工程化实战训练营"
	@echo "===================="
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

test-all: ## 运行所有课节的测试
	@for lesson in $(LESSONS); do \
		if [ -d $$lesson ] && [ -f $$lesson/Makefile ]; then \
			echo "\n========== Testing $$lesson =========="; \
			$(MAKE) -C $$lesson test || true; \
		fi \
	done

lint-all: ## 运行所有课节的代码检查
	@for lesson in $(LESSONS); do \
		if [ -d $$lesson ] && [ -f $$lesson/Makefile ]; then \
			echo "\n========== Linting $$lesson =========="; \
			$(MAKE) -C $$lesson lint || true; \
		fi \
	done
