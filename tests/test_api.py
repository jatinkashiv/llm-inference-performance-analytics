
import pytest

from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():

    with TestClient(app) as test_client:
        yield test_client


def test_root_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "running"
    assert data["docs"] == "/docs"


def test_get_models(client):

    response = client.get("/models")

    assert response.status_code == 200

    data = response.json()

    assert "total" in data
    assert "models" in data
    assert isinstance(data["models"], list)
    assert data["total"] == len(data["models"])


def test_get_engines(client):

    response = client.get("/engines")

    assert response.status_code == 200

    data = response.json()

    assert "total" in data
    assert "engines" in data
    assert isinstance(data["engines"], list)


def test_performance_summary(client):

    response = client.get("/performance/summary")

    assert response.status_code == 200

    data = response.json()

    assert "total_records" in data
    assert "total_models" in data
    assert "total_engines" in data

    assert data["total_records"] > 0


def test_model_performance(client):

    response = client.get("/performance/models")

    assert response.status_code == 200

    data = response.json()

    assert "total" in data
    assert "data" in data
    assert isinstance(data["data"], list)


def test_engine_performance(client):

    response = client.get("/performance/engines")

    assert response.status_code == 200

    data = response.json()

    assert "total" in data
    assert isinstance(data["data"], list)


def test_concurrency_performance(client):

    response = client.get("/performance/concurrency")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["data"], list)


def test_hardware_performance(client):

    response = client.get("/performance/hardware")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["data"], list)


def test_top_throughput(client):

    response = client.get(
        "/performance/top-throughput?limit=5"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["data"]) <= 5


def test_top_throughput_invalid_limit(client):

    response = client.get(
        "/performance/top-throughput?limit=0"
    )

    assert response.status_code == 422


def test_top_throughput_exceeds_max_limit(client):

    response = client.get(
        "/performance/top-throughput?limit=101"
    )

    assert response.status_code == 422


def test_compare_engines_same_engine(client):

    response = client.get(
        "/performance/compare-engines",
        params={
            "engine_a": "vLLM",
            "engine_b": "vLLM"
        }
    )

    # Same engine comparison should be rejected
    assert response.status_code == 400


def test_compare_engines_invalid_engine(client):

    response = client.get(
        "/performance/compare-engines",
        params={
            "engine_a": "INVALID_ENGINE",
            "engine_b": "ANOTHER_INVALID_ENGINE"
        }
    )

    assert response.status_code == 400


def test_compare_engines_success(client):

    # Get actual engines from the running application
    engines_response = client.get("/engines")
    engines = engines_response.json()["engines"]

    assert len(engines) >= 2

    response = client.get(
        "/performance/compare-engines",
        params={
            "engine_a": "vllm",
            "engine_b": "sglang"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["matched_configurations"] > 0
    assert data["engine_a"] == "vllm"
    assert data["engine_b"] == "sglang"
    assert isinstance(data["comparisons"], list)


def test_latency_percentiles(client):

    response = client.get(
        "/performance/latency-percentiles"
    )

    assert response.status_code == 200

    data = response.json()

    assert "total" in data
    assert "data" in data
    assert data["total"] > 0

    first_record = data["data"][0]

    assert "model" in first_record
    assert "engine" in first_record
    assert "avg_p50_latency_ms" in first_record
    assert "avg_p90_latency_ms" in first_record
    assert "avg_p99_latency_ms" in first_record
