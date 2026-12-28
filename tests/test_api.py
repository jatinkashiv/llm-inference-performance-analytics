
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
