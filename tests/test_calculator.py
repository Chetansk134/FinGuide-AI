
import pytest
from src.calculator import calculate_dti


def test_normal_dti_calculation():
    result = calculate_dti.invoke({
        "monthly_income": 5000,
        "monthly_debt": 1500
    })

    assert result["dti_percentage"] == 30.0


def test_zero_income():
    result = calculate_dti.invoke({
        "monthly_income": 0,
        "monthly_debt": 1500
    })

    assert "error" in result


def test_negative_income():
    result = calculate_dti.invoke({
        "monthly_income": -5000,
        "monthly_debt": 1500
    })

    assert "error" in result


def test_negative_debt():
    result = calculate_dti.invoke({
        "monthly_income": 5000,
        "monthly_debt": -1500
    })

    assert "error" in result


def test_zero_debt():
    result = calculate_dti.invoke({
        "monthly_income": 5000,
        "monthly_debt": 0
    })

    assert result["dti_percentage"] == 0.0


def test_nan_income():
    result = calculate_dti.invoke({
        "monthly_income": float("nan"),
        "monthly_debt": 1500
    })

    assert "error" in result


def test_infinite_income():
    result = calculate_dti.invoke({
        "monthly_income": float("inf"),
        "monthly_debt": 1500
    })

    assert "error" in result


def test_infinite_debt():
    result = calculate_dti.invoke({
        "monthly_income": 5000,
        "monthly_debt": float("inf")
    })

    assert "error" in result
