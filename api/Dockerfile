# API container — installs the workspace and runs uvicorn.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    KEO_DUCKDB_PATH=/data/keo.duckdb

WORKDIR /app

# System deps for duckdb / lxml.
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential libxml2-dev libxslt-dev curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
COPY analytics analytics
COPY api api
COPY ingestion ingestion
COPY scripts scripts

RUN pip install --upgrade pip wheel && pip install -e ".[dev]"

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -fsS http://localhost:8000/healthz || exit 1

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
