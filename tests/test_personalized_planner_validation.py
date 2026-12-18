
import pytest

from src.personalized_planner import generate_action_plan


VALID_DATA = {
    "gross_income": 60000,
    "take_home_income": 35000,
    "debt_payments": 15000,
    "housing": 15000,
    "food": 8000,
    "transportation": 3000,
    "utilities": 2500,
    "other_expenses": 2000,
    "starting_debt": 400000,
    "current_debt": 400000,
}


@pytest.mark.parametrize(
    "field,value",
    [
        ("gross_income", -5000),
        ("take_home_income", -1000),
        ("debt_payments", -500),
        ("housing", -2000),
        ("food", -1000),
        ("transportation", -500),
        ("utilities", -300),
        ("other_expenses", -200),
        ("starting_debt", -10000),
        ("current_debt", -5000),
    ],
)
def test_negative_values(field, value):
    data = VALID_DATA.copy()
    data[field] = value

    with pytest.raises(ValueError):
        generate_action_plan(data)


@pytest.mark.parametrize(
    "field,value",
    [
        ("gross_income", "hello"),
        ("take_home_income", float("nan")),
        ("housing", float("inf")),
        ("food", float("-inf")),
    ],
)
def test_invalid_numeric_values(field, value):
    data = VALID_DATA.copy()
    data[field] = value

    with pytest.raises(ValueError):
        generate_action_plan(data)


def test_take_home_exceeds_gross():
    data = VALID_DATA.copy()
    data["take_home_income"] = 70000

    with pytest.raises(ValueError):
        generate_action_plan(data)


def test_debt_payments_exceed_gross_generates_warning():
    data = VALID_DATA.copy()
    data["debt_payments"] = 70000

    plan = generate_action_plan(data)

    assert isinstance(plan, dict)

    high_priority_actions = [
        action for action in plan["priority_actions"]
        if action["priority"] == "High"
    ]

    assert len(high_priority_actions) > 0
    assert any(
        action["title"] == "Review your debt obligations"
        for action in high_priority_actions
    )


def test_current_debt_exceeds_starting_debt_generates_warning():
    data = VALID_DATA.copy()
    data["current_debt"] = 500000

    plan = generate_action_plan(data)

    assert any(
        "increasing debt balance" in action["title"].lower()
        for action in plan["priority_actions"]
    )


def test_zero_income_does_not_cause_division_error():
    data = VALID_DATA.copy()
    data["gross_income"] = 0
    data["take_home_income"] = 0
    data["debt_payments"] = 0

    plan = generate_action_plan(data)

    assert plan["financial_summary"]["dti_ratio"] is None


def test_valid_financial_data():
    plan = generate_action_plan(VALID_DATA)

    assert plan["financial_summary"]["monthly_income"] == 35000
    assert plan["financial_summary"]["monthly_obligations"] == 45500
    assert plan["financial_summary"]["cash_flow"] == -10500
    assert plan["financial_summary"]["dti_ratio"] == 25.0

