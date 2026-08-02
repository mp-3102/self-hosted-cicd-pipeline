import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from main import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200


def test_index_contains_expected_keys(client):
    response = client.get("/")
    data = response.get_json()
    assert "message" in data
    assert "environment" in data
    assert "version" in data


def test_health_returns_healthy(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"


def test_info_returns_service_name(client):
    response = client.get("/info")
    data = response.get_json()
    assert data["service"] == "cicd-registry-demo"


def test_404_on_unknown_route(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
