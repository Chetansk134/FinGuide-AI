
from src.debt_simulator import simulate_debt_repayment


# Test 1: Normal debt repayment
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

print("\nTEST 1: NORMAL REPAYMENT")
# Test 1B: Avalanche repayment

print("\nTEST 1B: AVALANCHE REPAYMENT")

result = simulate_debt_repayment(
    debts=debts,
    extra_payment=2000,
    strategy="avalanche"
)

print("Strategy:", result["strategy"])
print("Months:", result["months_to_payoff"])
print("Total interest:", result["total_interest"])
print("Total repayment:", result["total_repayment"])

result = simulate_debt_repayment(
    debts=debts,
    extra_payment=2000,
    strategy="snowball"
)

print("Strategy:", result["strategy"])
print("Months:", result["months_to_payoff"])
print("Total interest:", result["total_interest"])
print("Total repayment:", result["total_repayment"])


# Test 2: Negative extra payment
print("\nTEST 2: NEGATIVE EXTRA PAYMENT")

try:
    simulate_debt_repayment(debts, extra_payment=-500)
except ValueError as error:
    print("PASSED:", error)


# Test 3: Missing field
print("\nTEST 3: MISSING FIELD")

try:
    simulate_debt_repayment([
        {
            "name": "Credit Card",
            "balance": 20000,
            "minimum_payment": 1000
        }
    ])
except ValueError as error:
    print("PASSED:", error)


# Test 4: Duplicate debt names
print("\nTEST 4: DUPLICATE DEBT NAMES")

try:
    simulate_debt_repayment([
        {
            "name": "Loan",
            "balance": 10000,
            "interest_rate": 10,
            "minimum_payment": 500
        },
        {
            "name": "Loan",
            "balance": 15000,
            "interest_rate": 12,
            "minimum_payment": 700
        }
    ])
except ValueError as error:
    print("PASSED:", error)


# Test 5: Invalid NaN balance
print("\nTEST 5: NAN BALANCE")

try:
    simulate_debt_repayment([
        {
            "name": "Loan",
            "balance": float("nan"),
            "interest_rate": 10,
            "minimum_payment": 500
        }
    ])
except ValueError as error:
    print("PASSED:", error)


# Test 6: Empty debt name
print("\nTEST 6: EMPTY DEBT NAME")

try:
    simulate_debt_repayment([
        {
            "name": " ",
            "balance": 10000,
            "interest_rate": 10,
            "minimum_payment": 500
        }
    ])
except ValueError as error:
    print("PASSED:", error)

print("\nTEST 7: DIFFERENT STRATEGY PRIORITIES")

test_debts = [
    {
        "name": "Small Personal Loan",
        "balance": 10000,
        "interest_rate": 5,
        "minimum_payment": 500
    },
    {
        "name": "Large Credit Card",
        "balance": 30000,
        "interest_rate": 20,
        "minimum_payment": 1000
    }
]

snowball_result = simulate_debt_repayment(
    test_debts,
    extra_payment=1000,
    strategy="snowball"
)

avalanche_result = simulate_debt_repayment(
    test_debts,
    extra_payment=1000,
    strategy="avalanche"
)

print("Snowball first month:")
print(snowball_result["monthly_schedule"][0]["debts"])

print("Avalanche first month:")
print(avalanche_result["monthly_schedule"][0]["debts"])

print("Snowball interest:", snowball_result["total_interest"])
print("Avalanche interest:", avalanche_result["total_interest"])

print("\nTEST 8: MINIMUM PAYMENT ROLLOVER")

rollover_debts = [
    {
        "name": "Small Loan",
        "balance": 200,
        "interest_rate": 0,
        "minimum_payment": 500
    },
    {
        "name": "Large Loan",
        "balance": 10000,
        "interest_rate": 0,
        "minimum_payment": 500
    }
]

result = simulate_debt_repayment(
    rollover_debts,
    extra_payment=500,
    strategy="snowball"
)

print("Month 1:", result["monthly_schedule"][0]["debts"])
print("Month 2:", result["monthly_schedule"][1]["debts"])

print("\nTEST 9: INSUFFICIENT PAYMENTS")

try:
    simulate_debt_repayment(
        [
            {
                "name": "High Interest Loan",
                "balance": 10000,
                "interest_rate": 24,
                "minimum_payment": 100
            }
        ],
        extra_payment=0,
        strategy="snowball"
    )

    print("FAILED: Expected an insufficient-payment error.")

except ValueError as error:
    print("PASSED:", error)

print("\nTEST 10: ZERO INTEREST DEBT")

result = simulate_debt_repayment(
    [
        {
            "name": "Interest Free Loan",
            "balance": 12000,
            "interest_rate": 0,
            "minimum_payment": 1000
        }
    ],
    extra_payment=0,
    strategy="snowball"
)

print("Months:", result["months_to_payoff"])
print("Total interest:", result["total_interest"])
print("Total repayment:", result["total_repayment"])

print("\nTEST 11: ORIGINAL INPUT PRESERVATION")

import copy

original_debts = [
    {
        "name": "Personal Loan",
        "balance": 10000,
        "interest_rate": 12,
        "minimum_payment": 1000
    }
]

debts_before = copy.deepcopy(original_debts)

simulate_debt_repayment(
    original_debts,
    extra_payment=500,
    strategy="snowball"
)

if original_debts == debts_before:
    print("PASSED: Original debt data remains unchanged.")
else:
    print("FAILED: Original debt data was modified.")

print("\nTEST 12: SMALL BALANCE AND ROUNDING")

result = simulate_debt_repayment(
    [
        {
            "name": "Small Balance Loan",
            "balance": 10.25,
            "interest_rate": 0,
            "minimum_payment": 3.00
        }
    ],
    extra_payment=0,
    strategy="snowball"
)

print("Months:", result["months_to_payoff"])
print("Total interest:", result["total_interest"])
print("Total repayment:", result["total_repayment"])
print("Monthly schedule:")

for entry in result["monthly_schedule"]:
    print(entry)

print("\nTEST 13: PAYOFF THRESHOLD")

try:
    simulate_debt_repayment(
        [
            {
                "name": "Tiny Balance Loan",
                "balance": 0.004,
                "interest_rate": 0,
                "minimum_payment": 1
            }
        ],
        extra_payment=0,
        strategy="snowball"
    )

    print("FAILED: Expected ValueError was not raised.")

except ValueError as error:
    print("PASSED:", error)