
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.personalized_planner import generate_action_plan


def test_generate_action_plan():
    financial_data = {
        "gross_income": 60000,
        "take_home_income": 35000,
        "debt_payments": 15000,
        "housing": 15000,
        "food": 8000,
        "transportation": 3000,
        "utilities": 2500,
        "other_expenses": 2000,
        "starting_debt": 400000,
        "current_debt": 400000
    }

    plan = generate_action_plan(financial_data)

    assert plan["financial_summary"]["cash_flow"] == -10500
    assert len(plan["measurable_goals"]) > 0

    goal = plan["measurable_goals"][0]

    assert goal["target"] == 10500
    assert goal["timeframe"] == "30 days"

    print("\nMEASURABLE GOALS:")
    for goal in plan["measurable_goals"]:
        print(goal)
