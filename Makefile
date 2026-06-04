PYTHON ?= python3

.PHONY: install format lint test run-registry run-tuning-registry run-gateway run-neuro-web up down

install:
	$(PYTHON) -m pip install -e ".[dev]"

format:
	ruff format .

lint:
	ruff check .

test:
	pytest

run-registry:
	uvicorn service_registry.main:app --reload --app-dir middleware/service-registry/src --port 8053

run-tuning-registry:
	uvicorn tuning_registry.main:app --reload --app-dir middleware/tuning-registry/src --port 8069

run-gateway:
	uvicorn neuro_gateway.main:app --reload --app-dir gateway/api-gateway/src --port 8052

run-neuro-web:
	cd frontend/neuro-web && npm run dev

up:
	docker compose up -d

down:
	docker compose down
