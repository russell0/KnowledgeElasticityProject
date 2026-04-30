.PHONY: help setup seed dev stop test lint format reproduce clean infra-plan infra-apply api-spec estimate-rerun

PYTHON ?= python3
UV     ?= uv
PNPM   ?= pnpm

help:
	@echo "Knowledge Elasticity Observatory — make targets"
	@echo ""
	@echo "  setup           install Python and Node toolchains"
	@echo "  seed            generate synthetic panel + run estimation pipeline"
	@echo "  dev             docker-compose up the full stack on localhost"
	@echo "  stop            docker-compose down"
	@echo "  test            run all tests (Python + TypeScript + dbt)"
	@echo "  lint            run all linters (ruff, eslint, prettier, tflint)"
	@echo "  format          auto-format all code"
	@echo "  reproduce       reproduce a published estimate (ESTIMATE_ID=<id>)"
	@echo "  api-spec        regenerate OpenAPI spec from FastAPI"
	@echo "  estimate-rerun  re-run a single estimate (ESTIMATE_ID=<id>)"
	@echo "  infra-plan      terraform plan for ENV (dev|staging|prod)"
	@echo "  infra-apply     terraform apply (gated)"
	@echo "  clean           remove generated artifacts"

setup:
	@command -v $(UV) >/dev/null || (echo "Install uv: https://docs.astral.sh/uv/" && exit 1)
	@command -v $(PNPM) >/dev/null || (echo "Install pnpm: https://pnpm.io" && exit 1)
	$(UV) sync
	cd frontend && $(PNPM) install
	@echo "Setup complete."

seed:
	$(UV) run python scripts/generate_synthetic_data.py --out data/synthetic
	$(UV) run python scripts/load_panel_into_duckdb.py --in data/synthetic --db data/keo.duckdb
	cd transform && $(UV) run dbt deps && $(UV) run dbt seed --target dev && $(UV) run dbt build --target dev
	$(UV) run python -m analytics.elasticity.run_estimate --domain swe  --as-of 2026-04-01 --pre-registration v1.0
	$(UV) run python -m analytics.elasticity.run_estimate --domain math --as-of 2026-04-01 --pre-registration v1.0
	$(UV) run python -m analytics.elasticity.run_estimate --domain stats --as-of 2026-04-01 --pre-registration v1.0
	$(UV) run python -m analytics.elasticity.run_estimate --domain med  --as-of 2026-04-01 --pre-registration v1.0
	$(UV) run python -m analytics.elasticity.run_estimate --domain law  --as-of 2026-04-01 --pre-registration v1.0
	$(UV) run python -m analytics.elasticity.run_estimate --domain acad --as-of 2026-04-01 --pre-registration v1.0
	$(UV) run python -m analytics.elasticity.run_estimate --domain enc  --as-of 2026-04-01 --pre-registration v1.0
	$(UV) run python -m analytics.elasticity.run_estimate --domain cs   --as-of 2026-04-01 --pre-registration v1.0
	@echo "Seed complete. ε estimates written to PostgreSQL mart_estimates and MLflow."

dev:
	docker compose up --build -d
	@echo ""
	@echo "  Frontend:  http://localhost:3000"
	@echo "  API docs:  http://localhost:8000/docs"
	@echo "  Prefect:   http://localhost:4200"
	@echo "  Grafana:   http://localhost:3001"
	@echo "  MinIO:     http://localhost:9001 (admin/admin1234)"
	@echo "  Postgres:  localhost:5432  (keo/keo)"

stop:
	docker compose down

test:
	$(UV) run pytest -x --cov=analytics --cov=api --cov=ingestion --cov-report=term-missing
	cd frontend && $(PNPM) test
	cd transform && $(UV) run dbt test --target dev || true

lint:
	$(UV) run ruff check .
	$(UV) run mypy analytics api ingestion
	cd frontend && $(PNPM) lint
	cd frontend && $(PNPM) typecheck
	@command -v terraform >/dev/null && (cd infra && terraform fmt -recursive -check) || echo "terraform not installed; skipping"
	@command -v tflint >/dev/null && (cd infra && tflint --recursive) || echo "tflint not installed; skipping"

format:
	$(UV) run ruff format .
	$(UV) run ruff check --fix .
	cd frontend && $(PNPM) format
	@command -v terraform >/dev/null && (cd infra && terraform fmt -recursive) || true

reproduce:
	@if [ -z "$(ESTIMATE_ID)" ]; then echo "Usage: make reproduce ESTIMATE_ID=<id>"; exit 1; fi
	$(UV) run python -m analytics.reproducibility.reproduce --estimate-id $(ESTIMATE_ID)

api-spec:
	$(UV) run python -m api.cli openapi --out docs/openapi.json

estimate-rerun:
	@if [ -z "$(ESTIMATE_ID)" ]; then echo "Usage: make estimate-rerun ESTIMATE_ID=<id>"; exit 1; fi
	$(UV) run python -m analytics.elasticity.run_estimate --estimate-id $(ESTIMATE_ID) --rerun

infra-plan:
	@if [ -z "$(ENV)" ]; then echo "Usage: make infra-plan ENV=<dev|staging|prod>"; exit 1; fi
	cd infra/environments/$(ENV) && terraform init -backend=false && terraform plan

infra-apply:
	@if [ -z "$(ENV)" ]; then echo "Usage: make infra-apply ENV=<dev|staging|prod>"; exit 1; fi
	@if [ "$(ENV)" = "prod" ]; then echo "prod apply requires manual GitHub Actions environment approval"; exit 1; fi
	cd infra/environments/$(ENV) && terraform init && terraform apply

clean:
	rm -rf data/synthetic data/keo.duckdb data/mlruns
	rm -rf .pytest_cache .mypy_cache .ruff_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	cd frontend && rm -rf .next node_modules/.cache
