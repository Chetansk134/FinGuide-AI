
from src.financial_planner import compare_repayment_strategies
import pytest

@pytest.fixture
def sample_debts():
    return [
        {
            "name": "Credit Card",
            "balance": 20000,
            "interest_rate": 18,
            "minimum_payment": 1000
        },
        {
            "name": "Personal Loan",
            "balance": 50000,
            "interest_rate": 12,
            "minimum_payment": 2000
        },
        {
            "name": "Car Loan",
            "balance": 30000,
            "interest_rate": 9,
            "minimum_payment": 1500
        }
    ]

def test_compare_repayment_strategies():

    debts = [
        {
            "name": "Credit Card",
            "balance": 20000,
            "interest_rate": 18,
            "minimum_payment": 1000
        },
        {
            "name": "Personal Loan",
            "balance": 50000,
            "interest_rate": 12,
            "minimum_payment": 2000
        },
        {
            "name": "Car Loan",
            "balance": 30000,
            "interest_rate": 9,
            "minimum_payment": 1500
        }
    ]

    result = compare_repayment_strategies(
        debts,
        extra_payment=2000
    )

    assert result["recommended_strategy"] == "avalanche"
    assert result["interest_saved"] > 0
    assert result["snowball"]["months_to_payoff"] > 0
    assert result["avalanche"]["months_to_payoff"] > 0
    assert result["recommendation_reason"]


def test_save_interest_goal(sample_debts):
    result = compare_repayment_strategies(
        sample_debts,
        extra_payment=2000,
        goal="save_interest"
    )

    assert result["recommended_strategy"] == "avalanche"


def test_quick_wins_goal(sample_debts):
    result = compare_repayment_strategies(
        sample_debts,
        extra_payment=2000,
        goal="quick_wins"
    )

    assert result["recommended_strategy"] == "snowball"


def test_invalid_goal_raises_error(sample_debts):
    import pytest

    with pytest.raises(ValueError):
        compare_repayment_strategies(
            sample_debts,
            extra_payment=2000,
            goal="invalid"
        )


def test_balanced_goal_avalanche_saves_interest_and_finishes_sooner(monkeypatch):
    def mock_simulator(debts, extra_payment=0, strategy="snowball"):
        if strategy == "snowball":
            return {
                "strategy": "snowball",
                "months_to_payoff": 15,
                "total_interest": 1000
            }

        return {
            "strategy": "avalanche",
            "months_to_payoff": 12,
            "total_interest": 800
        }

    monkeypatch.setattr(
        "src.financial_planner.simulate_debt_repayment",
        mock_simulator
    )

    result = compare_repayment_strategies(
        [{"name": "Loan", "balance": 1000,
          "interest_rate": 10, "minimum_payment": 100}],
        goal="balanced"
    )

    assert result["recommended_strategy"] == "avalanche"


def test_balanced_goal_snowball_finishes_sooner(monkeypatch):
    def mock_simulator(debts, extra_payment=0, strategy="snowball"):
        if strategy == "snowball":
            return {
                "strategy": "snowball",
                "months_to_payoff": 12,
                "total_interest": 1000
            }

        return {
            "strategy": "avalanche",
            "months_to_payoff": 15,
            "total_interest": 800
        }

    monkeypatch.setattr(
        "src.financial_planner.simulate_debt_repayment",
        mock_simulator
    )

    result = compare_repayment_strategies(
        [{"name": "Loan", "balance": 1000,
          "interest_rate": 10, "minimum_payment": 100}],
        goal="balanced"
    )

    assert result["recommended_strategy"] == "balanced"


def test_balanced_goal_snowball_saves_interest_and_finishes_sooner(monkeypatch):
    def mock_simulator(debts, extra_payment=0, strategy="snowball"):
        if strategy == "snowball":
            return {
                "strategy": "snowball",
                "months_to_payoff": 12,
                "total_interest": 800
            }

        return {
            "strategy": "avalanche",
            "months_to_payoff": 15,
            "total_interest": 1000
        }

    monkeypatch.setattr(
        "src.financial_planner.simulate_debt_repayment",
        mock_simulator
    )

    result = compare_repayment_strategies(
        [{"name": "Loan", "balance": 1000,
          "interest_rate": 10, "minimum_payment": 100}],
        goal="balanced"
    )

    assert result["recommended_strategy"] == "snowball"


def test_balanced_goal_equal_interest_and_duration(monkeypatch):
    def mock_simulator(debts, extra_payment=0, strategy="snowball"):
        return {
            "strategy": strategy,
            "months_to_payoff": 12,
            "total_interest": 800
        }

    monkeypatch.setattr(
        "src.financial_planner.simulate_debt_repayment",
        mock_simulator
    )

    result = compare_repayment_strategies(
        [{"name": "Loan", "balance": 1000,
          "interest_rate": 10, "minimum_payment": 100}],
        goal="balanced"
    )

    assert result["recommended_strategy"] == "snowball"
