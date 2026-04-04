"""
Shared pytest fixtures.
"""

import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from app import app
from core.config import get_settings

settings = get_settings()

VALID_PAYLOAD = {
    "age": 35,
    "weight": 75.0,
    "height": 1.75,
    "income_lpa": 12.0,
    "smoker": False,
    "city": "Mumbai",
    "occupation": "private_job",
}

MOCK_PREDICTION = {
    "predicted_category": "Medium",
    "confidence": 0.78,
    "class_probabilities": {"Low": 0.10, "Medium": 0.78, "High": 0.12},
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth_headers():
    return {settings.API_KEY_HEADER: settings.API_KEY}
