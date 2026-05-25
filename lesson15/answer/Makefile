.PHONY: install test lint

install:
	pip install -e ".[dev]"

test:
	PYTHONPATH=src pytest test -q

lint:
	ruff check src test

