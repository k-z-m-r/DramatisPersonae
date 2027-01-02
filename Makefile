.DEFAULT_GOAL := help

.PHONY: help
help: ## Show this help
	@awk 'BEGIN {FS = ":.*## "} \
		/^##@/ {printf "\n%s\n", substr($$0, 5)} \
		/^[a-zA-Z_-]+:.*## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==============================================================================
##@ Python
# ==============================================================================

.PHONY: python-check python-format python-lint python-test

python-check: ## Type check the code with ty
	uv run --locked --group dev ty check

python-format: ## Format the code with Ruff
	uv run --locked --group dev ruff format

python-lint: ## Lint the code with Ruff, applying safe fixes
	uv run --locked --group dev ruff check --fix

python-test: ## Run the tests with coverage
	uv run --locked --group dev coverage run -m pytest
	uv run --locked --group dev coverage report

# ==============================================================================
##@ Project
# ==============================================================================

.PHONY: project-prek project-run project-run-dev project-typos project-zizmor

project-prek: ## Run all pre-commit hooks on every file with prek
	uv run --locked --group dev prek run --all-files --show-diff-on-failure

project-run: ## Run the app
	uv run --locked python -m dramatispersonae.main

project-run-dev: ## Run the app, restarting it when a Python file is saved
	uv run --locked --group dev watchfiles --filter python dramatispersonae.main.main dramatispersonae

project-typos: ## Check spelling with Typos
	uv run --locked --group dev typos

project-zizmor: ## Audit GitHub Actions workflows with zizmor
	uv run --locked --group dev zizmor .
