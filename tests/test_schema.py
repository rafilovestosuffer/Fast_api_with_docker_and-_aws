"""
Unit tests for Pydantic schemas and computed fields.
"""

import pytest
from pydantic import ValidationError
from schema.user_input import UserInput


def _make(**overrides):
    base = dict(
        age=35, weight=75.0, height=1.75,
        income_lpa=12.0, smoker=False,
        city="mumbai", occupation="private_job",
    )
    return UserInput(**{**base, **overrides})


# ── BMI ────────────────────────────────────────────────────────────────────────
def test_bmi_computed():
    u = _make(weight=70, height=1.75)
    assert round(u.bmi, 2) == round(70 / 1.75 ** 2, 2)


# ── Lifestyle risk ─────────────────────────────────────────────────────────────
def test_lifestyle_risk_high():
    u = _make(smoker=True, weight=100, height=1.70)   # BMI ~34.6
    assert u.lifestyle_risk == "high"


def test_lifestyle_risk_medium_smoker():
    u = _make(smoker=True, weight=60, height=1.75)    # BMI ~19.6
    assert u.lifestyle_risk == "medium"


def test_lifestyle_risk_medium_bmi():
    u = _make(smoker=False, weight=90, height=1.75)   # BMI ~29.4
    assert u.lifestyle_risk == "medium"


def test_lifestyle_risk_low():
    u = _make(smoker=False, weight=65, height=1.75)   # BMI ~21.2
    assert u.lifestyle_risk == "low"


# ── Age group ──────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("age,expected", [
    (20, "young"),
    (30, "adult"),
    (50, "middle_aged"),
    (65, "senior"),
])
def test_age_group(age, expected):
    assert _make(age=age).age_group == expected


# ── City tier ──────────────────────────────────────────────────────────────────
def test_city_tier_1():
    assert _make(city="mumbai").city_tier == 1


def test_city_tier_2():
    assert _make(city="jaipur").city_tier == 2


def test_city_tier_3():
    assert _make(city="unknowncity").city_tier == 3


def test_city_normalized():
    u = _make(city="  new delhi  ")
    assert u.city == "New Delhi"


# ── Field validation ───────────────────────────────────────────────────────────
def test_invalid_age_zero():
    with pytest.raises(ValidationError):
        _make(age=0)


def test_invalid_height_too_tall():
    with pytest.raises(ValidationError):
        _make(height=3.0)


def test_invalid_occupation():
    with pytest.raises(ValidationError):
        _make(occupation="doctor")
