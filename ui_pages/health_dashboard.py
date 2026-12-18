
"""UI page: Financial Health Dashboard."""

import pandas as pd
import plotly.express as px

from common import CURRENCIES, dti_band, html, st


def render_financial_health_dashboard() -> None:
    """Show monthly cash flow, DTI and debt repayment progress."""

    # Persistent values shared with the Personalized Action Plan.
    defaults = {
        "health_currency": "₹",
        "health_gross_income": 0.0,
        "health_take_home_income": 0.0,
        "health_monthly_debt": 0.0,
        "health_housing": 0.0,
        "health_utilities": 0.0,
        "health_groceries": 0.0,
        "health_transportation": 0.0,
        "health_other_expenses": 0.0,
        "health_original_debt": 0.0,
        "health_current_debt": 0.0,
    }

    for key, value in defaults.items():
        st.session_state.setdefault(key, value)

    html(
        '<div class="page-title">Financial Health Dashboard</div>'
        '<div class="page-desc">Bring your income, monthly obligations and debt '
        'repayment progress together in one view.</div>'
    )

    st.info(
        "Enter your own monthly figures. This dashboard calculates an overview "
        "from the information you provide; it does not connect to bank accounts."
    )

    # Currency
    symbol = st.selectbox(
        "Currency",
        options=list(CURRENCIES.keys()),
        format_func=lambda value: f"{value}  {CURRENCIES[value]}",
        key="health_currency",
    )

    # 1. Monthly income
    st.subheader("1. Monthly income")

    income_col1, income_col2 = st.columns(2)

    with income_col1:
        gross_input = st.number_input(
            f"Gross monthly income ({symbol})",
            step=100.0,
            key="health_gross_income",
        )

    with income_col2:
        take_home_input = st.number_input(
            f"Take-home monthly income ({symbol})",
            step=100.0,
            key="health_take_home_income",
            help="Income received after taxes and payroll deductions.",
        )

    gross_income = gross_input
    take_home_income = take_home_input

    # 2. Monthly obligations
    st.subheader("2. Monthly obligations")

    debt_col1, debt_col2 = st.columns(2)

    with debt_col1:
        monthly_debt_input = st.number_input(
            f"Monthly debt payments ({symbol})",
            step=50.0,
            key="health_monthly_debt",
            help="Include required monthly payments on credit cards and loans.",
        )

        housing_input = st.number_input(
            f"Housing / rent ({symbol})",
            step=50.0,
            key="health_housing",
        )

        utilities_input = st.number_input(
            f"Utilities ({symbol})",
            step=25.0,
            key="health_utilities",
        )

    with debt_col2:
        groceries_input = st.number_input(
            f"Food and groceries ({symbol})",
            step=25.0,
            key="health_groceries",
        )

        transportation_input = st.number_input(
            f"Transportation ({symbol})",
            step=25.0,
            key="health_transportation",
        )

        other_expenses_input = st.number_input(
            f"Other monthly expenses ({symbol})",
            step=25.0,
            key="health_other_expenses",
        )

    # 3. Debt repayment progress inputs
    st.subheader("3. Debt repayment progress")

    progress_col1, progress_col2 = st.columns(2)

    with progress_col1:
        original_debt_input = st.number_input(
            f"Starting total debt balance ({symbol})",
            step=500.0,
            key="health_original_debt",
            help="Enter the total balance when you began tracking repayment.",
        )

    with progress_col2:
        current_debt_input = st.number_input(
            f"Current outstanding debt balance ({symbol})",
            step=500.0,
            key="health_current_debt",
            help="Enter the latest combined balance across your debts.",
        )

    # Do not set min_value=0.0 on these number inputs. Allow negative values
    # to reach this validation block so they are rejected here, rather than
    # being treated as an out-of-range widget value while session_state keeps
    # the previous valid amount.
    input_values = [
        gross_input,
        take_home_input,
        monthly_debt_input,
        housing_input,
        utilities_input,
        groceries_input,
        transportation_input,
        other_expenses_input,
        original_debt_input,
        current_debt_input,
    ]

    if any(value is None or value < 0 for value in input_values):
        st.warning(
            "One or more amounts are invalid. Please enter values of zero "
            "or higher before viewing your financial overview."
        )
        return

    # Use the current values returned by the widgets.
    gross_income = float(gross_input)
    take_home_income = float(take_home_input)
    monthly_debt = float(monthly_debt_input)
    housing = float(housing_input)
    utilities = float(utilities_input)
    groceries = float(groceries_input)
    transportation = float(transportation_input)
    other_expenses = float(other_expenses_input)
    original_debt = float(original_debt_input)
    current_debt = float(current_debt_input)

    # Validate income before calculating or displaying financial metrics.
    if gross_income <= 0:
        st.warning(
            "Enter gross monthly income above zero to calculate your "
            "financial overview."
        )
        return

    if take_home_income > gross_income:
        st.warning(
            "Take-home income is higher than gross income. "
            "Please correct the figures before viewing your financial overview."
        )
        return

    living_expenses = {
        "Housing / rent": housing,
        "Utilities": utilities,
        "Food and groceries": groceries,
        "Transportation": transportation,
        "Other expenses": other_expenses,
    }

    total_living_expenses = sum(living_expenses.values())
    total_monthly_obligations = monthly_debt + total_living_expenses
    remaining_cash_flow = take_home_income - total_monthly_obligations

    st.divider()
    st.subheader("Your financial overview")

    # 4. DTI calculation
    dti = (monthly_debt / gross_income) * 100
    _, dti_label, dti_colour, dti_note = dti_band(dti)

    # 5. Financial metrics
    metric_cols = st.columns(4)

    metric_cols[0].metric(
        "Gross monthly income",
        f"{symbol}{gross_income:,.2f}",
    )

    metric_cols[1].metric(
        "Monthly obligations",
        f"{symbol}{total_monthly_obligations:,.2f}",
    )

    metric_cols[2].metric(
        "Debt-to-income ratio",
        f"{dti:.1f}%",
        delta=dti_label,
    )

    # Correctly distinguish positive, negative and zero cash flow.
    if remaining_cash_flow > 0:
        cash_status = "Surplus"
        cash_delta_color = "normal"
    elif remaining_cash_flow < 0:
        cash_status = "Deficit"
        cash_delta_color = "inverse"
    else:
        cash_status = "Break-even"
        cash_delta_color = "off"

    metric_cols[3].metric(
        "Remaining cash flow",
        f"{symbol}{remaining_cash_flow:,.2f}",
        delta=cash_status,
        delta_color=cash_delta_color,
    )

    st.markdown(
        f"**DTI assessment: "
        f"<span style='color:{dti_colour}'>{dti_label}</span>**",
        unsafe_allow_html=True,
    )
    st.caption(dti_note)

    # 6. Cash flow assessment
    if remaining_cash_flow > 0:
        st.success(
            f"You have {symbol}{remaining_cash_flow:,.2f} remaining "
            "after the listed monthly obligations."
        )
    elif remaining_cash_flow < 0:
        st.warning(
            "Your listed monthly obligations exceed take-home income by "
            f"{symbol}{abs(remaining_cash_flow):,.2f}. Review your expenses."
        )
    else:
        st.info(
            "Your listed monthly obligations equal your take-home income."
        )

    # 7. Monthly obligation breakdown
    st.subheader("Monthly obligation breakdown")

    breakdown_rows = [
        {"Category": "Debt payments", "Amount": monthly_debt},
        *[
            {"Category": category, "Amount": amount}
            for category, amount in living_expenses.items()
        ],
    ]

    breakdown_df = pd.DataFrame(breakdown_rows)
    nonzero_breakdown = breakdown_df[breakdown_df["Amount"] > 0]

    if nonzero_breakdown.empty:
        st.caption("Enter monthly obligation amounts to display the breakdown.")
    else:
        chart = px.pie(
            nonzero_breakdown,
            names="Category",
            values="Amount",
            hole=0.55,
            title="Share of monthly obligations",
        )

        chart.update_layout(
            template="plotly_white",
            height=390,
            margin=dict(l=20, r=20, t=60, b=20),
            legend_title_text="",
        )

        st.plotly_chart(chart, use_container_width=True)

    # 8. Debt repayment progress
    st.subheader("Debt repayment progress")

    if original_debt <= 0:
        st.caption(
            "Enter a starting total debt balance above zero "
            "to calculate repayment progress."
        )

    elif current_debt > original_debt:
        st.warning(
            "The current debt balance is higher than the starting balance. "
            "Check both values; progress is not calculated for this input."
        )

    else:
        amount_repaid = original_debt - current_debt
        repayment_progress = amount_repaid / original_debt

        progress_metric_cols = st.columns(3)

        progress_metric_cols[0].metric(
            "Starting debt",
            f"{symbol}{original_debt:,.2f}",
        )

        progress_metric_cols[1].metric(
            "Amount reduced",
            f"{symbol}{amount_repaid:,.2f}",
        )

        progress_metric_cols[2].metric(
            "Current debt",
            f"{symbol}{current_debt:,.2f}",
        )

        st.progress(repayment_progress)

        st.write(
            f"**{repayment_progress * 100:.1f}% "
            "of the starting balance has been paid down.**"
        )

    st.caption(
        "DTI = monthly debt payments ÷ gross monthly income × 100. "
        "Remaining cash flow = take-home income − debt payments − "
        "other listed expenses. This is an educational budgeting overview."
    )
