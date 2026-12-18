
import math
from langchain_core.tools import tool


@tool
def calculate_dti(monthly_income: float, monthly_debt: float):
    """
    Calculate the Debt-to-Income (DTI) ratio.

    DTI = (Monthly Debt Payments / Gross Monthly Income) * 100
    """

    # STEP 1: Validate finite numeric values.
    if not math.isfinite(monthly_income):
        return {
            "error": "Monthly income must be a finite number."
        }

    if not math.isfinite(monthly_debt):
        return {
            "error": "Monthly debt payments must be a finite number."
        }

    # STEP 2: Validate monthly income.
    if monthly_income <= 0:
        return {
            "error": (
                "Monthly income must be greater than zero. "
                "DTI cannot be calculated."
            )
        }

    # STEP 3: Validate monthly debt payments.
    if monthly_debt < 0:
        return {
            "error": "Monthly debt payments cannot be negative."
        }

    # STEP 4: Calculate DTI.
    dti = (monthly_debt / monthly_income) * 100

    return {
        "monthly_income": monthly_income,
        "monthly_debt": monthly_debt,
        "dti_percentage": round(dti, 2)
    }


if __name__ == "__main__":

    result = calculate_dti.invoke({
        "monthly_income": 5000,
        "monthly_debt": 1500
    })

    print("FIN GUIDE AI - DTI CALCULATOR")
    print("-----------------------------")

    if "error" in result:
        print("Error:", result["error"])
    else:
        print(f"Monthly Income: ${result['monthly_income']}")
        print(f"Monthly Debt: ${result['monthly_debt']}")
        print(f"DTI Ratio: {result['dti_percentage']}%")
