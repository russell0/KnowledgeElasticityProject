"""Smoke + contract tests for the public API."""
from __future__ import annotations

from fastapi.testclient import TestClient


def test_health(api_client: TestClient) -> None:
    r = api_client.get("/healthz")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["version"]


def test_ready(api_client: TestClient) -> None:
    r = api_client.get("/readyz")
    assert r.status_code == 200
    assert r.json()["database_reachable"] is True


def test_list_domains(api_client: TestClient) -> None:
    r = api_client.get("/api/v1/domains")
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 8
    ids = [d["domain_id"] for d in items]
    assert ids == ["swe", "math", "stats", "med", "law", "acad", "enc", "cs"]


def test_get_domain(api_client: TestClient) -> None:
    r = api_client.get("/api/v1/domains/swe")
    assert r.status_code == 200
    d = r.json()
    assert d["domain_id"] == "swe"
    assert d["primary_effort_proxy"]


def test_get_domain_unknown_returns_404(api_client: TestClient) -> None:
    r = api_client.get("/api/v1/domains/xyz")
    assert r.status_code == 422  # path enum validation


def test_effort_series(api_client: TestClient) -> None:
    r = api_client.get("/api/v1/domains/swe/effort")
    assert r.status_code == 200
    items = r.json()
    assert len(items) > 0
    assert "effort_indexed" in items[0]


def test_capability_series(api_client: TestClient) -> None:
    r = api_client.get("/api/v1/domains/math/capability")
    assert r.status_code == 200
    items = r.json()
    assert items[0]["capability_index"] >= 0
    assert items[0]["capability_index"] <= 1


def test_rollouts(api_client: TestClient) -> None:
    r = api_client.get("/api/v1/rollouts")
    assert r.status_code == 200
    assert len(r.json()) >= 5


def test_get_estimate_by_id(api_client: TestClient) -> None:
    r = api_client.get("/api/v1/estimates/keo-swe-v10-test1")
    assert r.status_code == 200
    body = r.json()
    assert body["domain_id"] == "swe"


def test_reproduce_metadata(api_client: TestClient) -> None:
    r = api_client.get("/api/v1/estimates/keo-swe-v10-test1/reproduce")
    assert r.status_code == 200
    body = r.json()
    assert body["command"].startswith("make reproduce ESTIMATE_ID=")
    assert body["data_provenance"] in {"synthetic", "real"}


def test_openapi_spec(api_client: TestClient) -> None:
    r = api_client.get("/openapi.json")
    assert r.status_code == 200
    spec = r.json()
    assert "paths" in spec
    assert "/api/v1/domains" in spec["paths"]
