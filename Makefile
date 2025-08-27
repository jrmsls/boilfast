# Makefile for boilfast
# Usage: make <target>
POETRY ?= poetry
RUN     = $(POETRY) run

TEST_ENV = DEBUG=true \
           JWT_SECRET=test-secret \
           EMAIL_ENABLED=false \
           RATE_LIMIT_ENABLED=false \
           CACHE_ENABLED=false \
           TRUSTED_HOSTS=localhost,127.0.0.1,testserver

.PHONY: help setup precommit lint ruff format typecheck security test \
        coverage ci clean dev

help:
	@echo "Targets:"
	@echo "  setup       Install deps (incl. dev) via Poetry"
	@echo "  precommit   Install pre-commit hooks"
	@echo "  lint        Ruff (fix) + mypy + bandit"
	@echo "  ruff        Ruff check (fix)"
	@echo "  format      Ruff format"
	@echo "  typecheck   mypy on src/"
	@echo "  security    bandit scan"
	@echo "  test        pytest with sane env"
	@echo "  coverage    pytest w/ coverage (term + xml)"
	@echo "  ci          format + lint + test + coverage"
	@echo "  clean       Drop caches, coverage artifacts"
	@echo "  dev         uvicorn --reload"

setup:
	$(POETRY) install

precommit:
	$(RUN) pre-commit install

lint: ruff typecheck security

ruff:
	$(RUN) ruff check . --fix

format:
	$(RUN) ruff format .

typecheck:
	$(RUN) mypy src

security:
	$(RUN) bandit -c bandit.yml -q -r src

test:
	$(TEST_ENV) $(RUN) pytest -q -v --maxfail=1 --disable-warnings

coverage:
	$(TEST_ENV) $(RUN) pytest -q -v --cov=src --cov-report=term \
		--cov-report=xml

ci: format lint test coverage

clean:
	@find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	@rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage \
		coverage.xml

dev:
	$(RUN) uvicorn boilfast.main:app --reload --port 8000
