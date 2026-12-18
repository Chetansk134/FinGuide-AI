
from src.debt_simulator import simulate_debt_repayment


def compare_repayment_strategies(
    debts,
    extra_payment=0,
    goal="save_interest"
):
    valid_goals = ["save_interest", "quick_wins", "balanced"]

    if goal not in valid_goals:
        raise ValueError(
            f"Invalid goal. Choose one of: {valid_goals}"
        )

    snowball = simulate_debt_repayment(
        debts,
        extra_payment=extra_payment,
        strategy="snowball"
    )

    avalanche = simulate_debt_repayment(
        debts,
        extra_payment=extra_payment,
        strategy="avalanche"
    )

    interest_saved = round(
        snowball["total_interest"] - avalanche["total_interest"],
        2
    )

    months_difference = (
        snowball["months_to_payoff"] -
        avalanche["months_to_payoff"]
    )

    if goal == "save_interest":
        recommendation = "avalanche"
        reason = (
            "Avalanche prioritizes debts with higher interest rates "
            "and is generally the better choice for minimizing interest."
        )

    elif goal == "quick_wins":
        recommendation = "snowball"
        reason = (
            "Snowball prioritizes smaller balances, helping you "
            "clear individual debts sooner and build motivation."
        )

    else:
        if interest_saved > 0 and months_difference >= 0:
            recommendation = "avalanche"
            reason = (
                "Avalanche saves interest and takes the same amount "
                "of time or less than Snowball in this simulation."
            )

        elif interest_saved > 0 and months_difference < 0:
            recommendation = "balanced"
            reason = (
                "Avalanche saves interest, while Snowball pays off "
                "the debt portfolio sooner. This is a trade-off between "
                "saving money and achieving quicker debt freedom."
            )

        elif interest_saved < 0 and months_difference <= 0:
            recommendation = "snowball"
            reason = (
                "Snowball has lower simulated interest and takes "
                "the same amount of time or less than Avalanche."
            )

        elif interest_saved < 0 and months_difference > 0:
            recommendation = "balanced"
            reason = (
                "Snowball saves interest, while Avalanche pays off "
                "the debt portfolio sooner. This is a trade-off between "
                "saving money and achieving quicker debt freedom."
            )

        elif months_difference > 0:
            recommendation = "avalanche"
            reason = (
                "Both strategies have the same simulated interest cost, "
                "but Avalanche pays off the debt portfolio sooner."
            )

        else:
            recommendation = "snowball"
            reason = (
                "Both strategies have the same simulated interest cost. "
                "Snowball is selected for its psychological benefit of "
                "clearing smaller debts first."
            )

    return {
        "goal": goal,
        "snowball": snowball,
        "avalanche": avalanche,
        "interest_saved": interest_saved,
        "months_difference": months_difference,
        "recommended_strategy": recommendation,
        "recommendation_reason": reason
    }
