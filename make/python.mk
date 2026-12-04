# Python: format, lint, types, import contracts and tests with the coverage floor, over every
# Python file in the repository. The pattern for another language: a make/<language>.mk that
# appends its targets to CHECKS and its catalog names (scripts/toolchains.toml) to COVERS.

COVERS += python
CHECKS += format-check lint types imports coverage

.PHONY: test fmt lint types imports format-check coverage

test:  ## pytest only
	$(UV_RUN) pytest

fmt:  ## Format the Python code
	$(UV_RUN) ruff format

lint:
	$(UV_RUN) ruff check

types:
	$(UV_RUN) mypy

imports:
	$(UV_RUN) lint-imports

format-check:
	$(UV_RUN) ruff format --check

coverage:  ## pytest with the coverage floor from pyproject.toml
	$(UV_RUN) pytest --cov --cov-report=term-missing
