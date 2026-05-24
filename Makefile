PYTHON ?= python3

.PHONY: install format lint test run-registry up down

install:
	$(PYTHON) -m pip install -e ".[dev]"

format:
	ruff format .

lint:
	ruff check .

test:
	pytest

run-registry:
	uvicorn service_registry.main:app --reload --app-dir middleware/service-registry/src

up:
	docker compose up -d

down:
	docker compose down
