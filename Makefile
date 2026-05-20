.PHONY: help install install-dev lint format typecheck test clean run

PYTHON ?= python
VENV ?= .venv
INSTALL_DIR ?= $(HOME)/dev/bin

help: ## 📖 Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## 📦 Install package and copy binary to $(INSTALL_DIR)
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/python -m pip install -e .
	mkdir -p $(INSTALL_DIR)
	cp $(VENV)/bin/animus $(INSTALL_DIR)/animus

install-dev: ## 🛠  Install with dev dependencies
	$(PYTHON) -m pip install -e ".[dev]"

lint: ## 🔍 Lint with ruff
	ruff check src

format: ## ✨ Format code with ruff
	ruff format src
	ruff check --fix src

typecheck: ## 🔬 Run static type checking with mypy
	mypy src

test: ## ✅ Run test suite with pytest
	pytest

clean: ## 🧹 Remove build artifacts and caches
	rm -rf build dist *.egg-info
	rm -rf .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

run: ## 🎬 Run a sample generation (requires examples/cat.jpg)
	animus generate \
		--image examples/image.png \
		--prompt "the woman in the image blinks" \
		--output out/sample.mp4 \
		--seed 42
