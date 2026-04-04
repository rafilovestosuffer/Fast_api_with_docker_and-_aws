"""
Integration tests for API endpoints.
"""

from unittest.mock import patch
from tests.conftest import VALID_PAYLOAD, MOCK_PREDICTION


def test_home(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "message" in r.json()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert "status" in data
    assert "version" in data
    assert "model_loaded" in data


def test_predict_no_api_key(client):
    r = client.post("/predict", json=VALID_PAYLOAD)
    assert r.status_code == 401


def test_predict_wrong_api_key(client):
    r = client.post("/predict", json=VALID_PAYLOAD, headers={"X-API-Key": "wrong"})
    assert r.status_code == 401


def test_predict_success(client, auth_headers):
    with patch("app.predict_output", return_value=MOCK_PREDICTION), \
         patch("app.model", new=object()):
        r = client.post("/predict", json=VALID_PAYLOAD, headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["predicted_category"] in ("Low", "Medium", "High")
    assert 0 <= data["confidence"] <= 1
    assert set(data["class_probabilities"].keys()) == {"Low", "Medium", "High"}


def test_predict_invalid_age(client, auth_headers):
    payload = {**VALID_PAYLOAD, "age": 200}
    r = client.post("/predict", json=payload, headers=auth_headers)
    assert r.status_code == 422


def test_predict_invalid_occupation(client, auth_headers):
    payload = {**VALID_PAYLOAD, "occupation": "astronaut"}
    r = client.post("/predict", json=payload, headers=auth_headers)
    assert r.status_code == 422


def test_predict_missing_fields(client, auth_headers):
    r = client.post("/predict", json={"age": 30}, headers=auth_headers)
    assert r.status_code == 422


def test_response_has_request_id_header(client):
    r = client.get("/health")
    assert "x-request-id" in r.headers


def test_response_has_timing_header(client):
    r = client.get("/health")
    assert "x-response-time" in r.headers
