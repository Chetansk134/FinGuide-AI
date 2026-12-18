
import math


def simulate_debt_repayment(debts, extra_payment=0, strategy="snowball"):
    """
    Simulate debt repayment using Snowball or Avalanche strategy.

    Each debt must contain:
        name: Debt name
        balance: Outstanding balance
        interest_rate: Annual interest rate (%)
        minimum_payment: Minimum monthly payment
    """

    if strategy not in ("snowball", "avalanche"):
        raise ValueError("Strategy must be snowball or avalanche.")

    if not isinstance(extra_payment, (int, float)) or isinstance(extra_payment, bool):
        raise ValueError("Extra payment must be a valid number.")

    if not math.isfinite(extra_payment) or extra_payment < 0:
        raise ValueError("Extra payment must be finite and non-negative.")

    if not isinstance(debts, list) or not debts:
        raise ValueError("At least one debt is required.")

    accounts = []
    debt_names = set()

    required_fields = {
        "name",
        "balance",
        "interest_rate",
        "minimum_payment"
    }

    for index, debt in enumerate(debts):

        if not isinstance(debt, dict):
            raise ValueError(
                f"Debt at position {index + 1} must be a dictionary."
            )

        missing_fields = required_fields - debt.keys()

        if missing_fields:
            raise ValueError(
                f"Debt at position {index + 1} is missing fields: "
                f"{', '.join(sorted(missing_fields))}"
            )

        name = debt["name"]

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Debt name must be a non-empty string.")

        name = name.strip()

        if name in debt_names:
            raise ValueError(f"Duplicate debt name: {name}")

        debt_names.add(name)

        try:
            balance = float(debt["balance"])
            interest_rate = float(debt["interest_rate"])
            minimum_payment = float(debt["minimum_payment"])

        except (TypeError, ValueError):
            raise ValueError(
                f"Debt '{name}' must have valid numeric financial values."
            )

        if not all(math.isfinite(value) for value in (
            balance, interest_rate, minimum_payment
        )):
            raise ValueError(
                f"Debt '{name}' contains a non-finite financial value."
            )

        if balance <= 0:
            raise ValueError("Debt balance must be positive.")

        # Currency balances must have at least one cent.
        if round(balance, 2) <= 0:
            raise ValueError(
                f"Debt '{name}' balance must be at least 0.01."
            )

        if interest_rate < 0:
            raise ValueError("Interest rate cannot be negative.")

        if minimum_payment <= 0:
            raise ValueError("Minimum payment must be positive.")

        accounts.append({
            "name": name,
            "balance": balance,
            "interest_rate": interest_rate,
            "minimum_payment": minimum_payment
        })

    # Store original total debt after processing all accounts.
    original_total_debt = sum(
        debt["balance"] for debt in accounts
    )

    total_interest = 0
    monthly_schedule = []
    month = 0
    max_months = 1200

    # Continue until every debt is fully paid.
    while any(debt["balance"] > 0 for debt in accounts):

        month += 1

        if month > max_months:
            raise ValueError(
                "Debt repayment exceeded the simulation limit."
            )

        monthly_interest = 0

        # STEP 1: Add monthly interest.
        for debt in accounts:

            if debt["balance"] > 0:

                interest = (
                    debt["balance"]
                    * (debt["interest_rate"] / 100)
                    / 12
                )

                debt["balance"] += interest
                monthly_interest += interest

        total_interest += monthly_interest

        # STEP 2: Calculate total monthly repayment budget.
        monthly_budget = (
            sum(debt["minimum_payment"] for debt in accounts)
            + extra_payment
        )

        # STEP 3: Pay minimum amounts first.
        minimum_paid = 0

        for debt in accounts:

            if debt["balance"] > 0:

                payment = min(
                    debt["balance"],
                    debt["minimum_payment"]
                )

                debt["balance"] = round(
                    debt["balance"] - payment, 2
                )

                minimum_paid += payment

        # STEP 4: Calculate remaining available budget.
        remaining_budget = round(
            monthly_budget - minimum_paid, 2
        )

        # STEP 5: Allocate remaining budget by strategy.
        if strategy == "snowball":
            priority = sorted(
                accounts,
                key=lambda debt: debt["balance"]
            )

        else:
            priority = sorted(
                accounts,
                key=lambda debt: debt["interest_rate"],
                reverse=True
            )

        for debt in priority:

            if remaining_budget <= 0:
                break

            if debt["balance"] <= 0:
                continue

            payment = min(
                debt["balance"],
                remaining_budget
            )

            debt["balance"] = round(
                debt["balance"] - payment, 2
            )

            remaining_budget = round(
                remaining_budget - payment, 2
            )

        # STEP 6: Record monthly progress.
        remaining_balance = round(
            sum(debt["balance"] for debt in accounts), 2
        )

        debt_breakdown = {
            debt["name"]: round(debt["balance"], 2)
            for debt in accounts
        }

        monthly_schedule.append({
            "month": month,
            "interest_paid": round(monthly_interest, 2),
            "remaining_balance": remaining_balance,
            "debts": debt_breakdown
        })

        # STEP 7: Prevent infinite loops.
        if (
            month > 1
            and monthly_schedule[-1]["remaining_balance"]
            >= monthly_schedule[-2]["remaining_balance"]
            and monthly_schedule[-1]["remaining_balance"] > 0
        ):
            raise ValueError(
                "Payments are insufficient to reduce the debt."
            )

    return {
        "strategy": strategy,
        "months_to_payoff": month,
        "total_interest": round(total_interest, 2),
        "total_repayment": round(
            original_total_debt + total_interest, 2
        ),
        "monthly_schedule": monthly_schedule
    }
