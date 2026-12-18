
import math


def generate_action_plan(financial_data):
    """
    Generate a personalized financial action plan
    from the user's monthly financial information.
    """

    # Step 1: Validate input
    if not isinstance(financial_data, dict):
        raise ValueError(
            "Financial data must be provided as a dictionary."
        )

    required_fields = [
        "gross_income",
        "take_home_income",
        "debt_payments",
        "housing",
        "food",
        "transportation",
        "utilities",
        "other_expenses",
        "starting_debt",
        "current_debt",
    ]

    values = {}

    for field in required_fields:

        if field not in financial_data:
            raise ValueError(
                f"Missing required financial field: {field}"
            )

        raw_value = financial_data[field]

        if isinstance(raw_value, bool):
            raise ValueError(
                f"{field} must be a valid number."
            )

        try:
            value = float(raw_value)

        except (TypeError, ValueError, OverflowError):
            raise ValueError(
                f"{field} must be a valid number."
            )

        if not math.isfinite(value):
            raise ValueError(
                f"{field} must be a finite number."
            )

        if value < 0:
            raise ValueError(
                f"{field} cannot be negative."
            )

        values[field] = value

    # Step 2: Validate financial relationships
    if values["gross_income"] == 0 and values["debt_payments"] > 0:
        raise ValueError(
            "Gross income must be greater than zero "
            "when debt payments exist."
        )

    if values["take_home_income"] > values["gross_income"]:
        raise ValueError(
            "Take-home income cannot exceed gross income."
        )

    # Step 3: Extract validated values
    gross_income = values["gross_income"]
    take_home_income = values["take_home_income"]
    debt_payments = values["debt_payments"]
    housing = values["housing"]
    food = values["food"]
    transportation = values["transportation"]
    utilities = values["utilities"]
    other_expenses = values["other_expenses"]
    starting_debt = values["starting_debt"]
    current_debt = values["current_debt"]

    # Step 4: Calculate financial metrics
    total_obligations = (
        debt_payments
        + housing
        + food
        + transportation
        + utilities
        + other_expenses
    )

    # Round cash flow to currency precision before classification.
    cash_flow = round(
        take_home_income - total_obligations,
        2
    )

    dti = (
        (debt_payments / gross_income) * 100
        if gross_income > 0
        else None
    )

    # Do not report negative debt repayment progress.
    if starting_debt > 0 and current_debt <= starting_debt:

        debt_repaid = starting_debt - current_debt

        debt_progress = (
            debt_repaid / starting_debt
        ) * 100

    else:
        debt_progress = None

    # Step 5: Initialize action plan
    plan = {
        "financial_summary": {
            "monthly_income": round(take_home_income, 2),
            "monthly_obligations": round(total_obligations, 2),
            "cash_flow": cash_flow,
            "dti_ratio": (
                round(dti, 2)
                if dti is not None
                else None
            ),
            "debt_progress": (
                round(debt_progress, 2)
                if debt_progress is not None
                else None
            ),
        },
        "priority_actions": [],
        "short_term_goals": [],
        "long_term_goals": [],
        "measurable_goals": [],
    }

    # Step 6: Priority 1 - Cash flow
    if cash_flow < 0:

        deficit = abs(cash_flow)

        plan["priority_actions"].append({
            "priority": "High",
            "title": "Address your monthly budget deficit",
            "description": (
                f"Your monthly expenses exceed your take-home income "
                f"by {deficit:.2f}. Review flexible expenses "
                "and identify ways to increase income or reduce costs."
            ),
        })

        plan["short_term_goals"].append(
            "Prepare a revised monthly budget that brings expenses "
            "within take-home income."
        )

        plan["measurable_goals"].append({
            "title": "Eliminate your monthly budget deficit",
            "target": deficit,
            "unit": "monthly currency reduction",
            "timeframe": "30 days",
            "description": (
                f"Reduce expenses or increase income by at least "
                f"{deficit:.2f} per month so that your expenses "
                "do not exceed your take-home income."
            ),
        })

    elif cash_flow == 0:

        plan["priority_actions"].append({
            "priority": "High",
            "title": "Create a monthly cash buffer",
            "description": (
                "Your listed expenses use all your take-home income. "
                "Look for opportunities to create some monthly surplus."
            ),
        })

        savings_target = round(
            take_home_income * 0.05,
            2
        )

        if savings_target > 0:
            plan["measurable_goals"].append({
                "title": "Create a positive monthly cash buffer",
                "target": savings_target,
                "unit": "monthly savings",
                "timeframe": "60 days",
                "description": (
                    "Work toward creating a monthly surplus equal to "
                    "5% of your take-home income."
                ),
            })

    else:

        plan["priority_actions"].append({
            "priority": "Normal",
            "title": "Maintain positive cash flow",
            "description": (
                f"You have {cash_flow:.2f} remaining after listed "
                "expenses. Consider how to allocate this amount "
                "toward savings and financial goals."
            ),
        })

        plan["short_term_goals"].append(
            "Track monthly spending and maintain a positive cash flow."
        )

        savings_target = round(
            cash_flow * 0.10,
            2
        )

        if savings_target > 0:
            plan["measurable_goals"].append({
                "title": "Build a monthly savings habit",
                "target": savings_target,
                "unit": "monthly savings",
                "timeframe": "30 days",
                "description": (
                    "Aim to save 10% of your current monthly surplus "
                    "while maintaining positive cash flow."
                ),
            })

    # Step 7: Priority 2 - Debt-to-income ratio
    if dti is not None and dti >= 36:

        plan["priority_actions"].append({
            "priority": "High",
            "title": "Review your debt obligations",
            "description": (
                f"Your DTI is {dti:.1f}%. Review your debt commitments "
                "and explore ways to manage monthly payments."
            ),
        })

        target_debt_payment = gross_income * 0.35

        reduction_needed = max(
            0,
            debt_payments - target_debt_payment
        )

        plan["measurable_goals"].append({
            "title": "Work toward reducing your DTI",
            "target": round(reduction_needed, 2),
            "unit": "monthly debt payment reduction",
            "timeframe": "90 days",
            "description": (
                "Review your debt commitments and work toward "
                "monthly debt payments below 35% of gross income. "
                "This is an illustrative planning target, not a "
                "universal lending standard."
            ),
        })

    elif dti is not None:

        plan["priority_actions"].append({
            "priority": "Normal",
            "title": "Monitor your debt-to-income ratio",
            "description": (
                f"Your DTI is {dti:.1f}%. Continue monitoring "
                "your debt payments relative to gross income."
            ),
        })

    # Step 8: Priority 3 - Debt repayment progress
    if starting_debt > 0 and current_debt > starting_debt:

        plan["priority_actions"].append({
            "priority": "High",
            "title": "Review your increasing debt balance",
            "description": (
                "Your current debt is higher than your starting balance. "
                "Review new borrowing, interest and repayment activity."
            ),
        })

    elif current_debt > 0:

        plan["long_term_goals"].append(
            "Create a realistic debt repayment plan and monitor "
            "your outstanding balance regularly."
        )

        plan["measurable_goals"].append({
            "title": "Track your outstanding debt",
            "target": round(current_debt, 2),
            "unit": "current debt balance",
            "timeframe": "Monthly review",
            "description": (
                "Record your outstanding debt balance every month "
                "and compare it with the previous month's balance."
            ),
        })

    elif current_debt == 0 and starting_debt > 0:

        plan["long_term_goals"].append(
            "Maintain your debt-free position and avoid unnecessary borrowing."
        )

    # Step 9: General budgeting goal
    if not plan["long_term_goals"]:

        plan["long_term_goals"].append(
            "Build sustainable financial habits and review your "
            "financial position regularly."
        )

    return plan
