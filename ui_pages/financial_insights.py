
"""UI page: Financial Insights."""

import hashlib
import json

import pandas as pd
import plotly.express as px

from common import html, st
from src.financial_planner import compare_repayment_strategies


def _create_input_signature(debts, extra_payment, goal):
    """Create a signature to detect changes in repayment inputs."""
    payload = {
        "debts": debts,
        "extra_payment": extra_payment,
        "goal": goal,
    }
    serialized = json.dumps(payload, sort_keys=True)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _get_debt_balance(balance_map, debt_name):
    """Retrieve a debt balance without silently treating missing data as zero."""
    if debt_name not in balance_map:
        raise ValueError(
            f"Repayment schedule is missing the debt: {debt_name}"
        )

    balance = float(balance_map[debt_name])

    if not pd.notna(balance) or balance < 0:
        raise ValueError(
            f"Invalid remaining balance for debt: {debt_name}"
        )

    return balance


def render_insights() -> None:
    html(
        '<div class="page-title">Financial Insights</div>'
        '<div class="page-desc">Core concepts, in short.</div>'
    )

    # --------------------------------------------------
    # DTI EDUCATION
    # --------------------------------------------------

    st.markdown("##### Where your DTI sits")

    html("""
    <div class="scale"><div></div><div></div><div></div></div>
    <div class="scale-labels">
        <span>0%</span>
        <span>36%</span>
        <span>43%</span>
        <span>60%+</span>
    </div>
    """)

    st.write("")

    topics = {
        "💳 Debt management": (
            "List every debt, pay minimums on time, then pick a repayment "
            "order (smallest balance first or highest interest first) "
            "that you can stick to."
        ),
        "📄 Credit reports": (
            "A credit report records your credit history: accounts, payment "
            "behaviour and lender inquiries. Check it regularly for errors."
        ),
        "🧮 Debt-to-income ratio": (
            "DTI compares monthly debt payments with gross monthly income. "
            "Lenders use it to judge how much more debt you can carry."
        ),
        "📈 Financial planning": (
            "Track income and expenses, set realistic goals and review "
            "your spending habits on a regular schedule."
        ),
    }

    for title, body in topics.items():
        with st.expander(title):
            st.write(body)

    st.info(
        "Use the Financial Assistant to ask about topics covered "
        "in the CFPB documents."
    )

    st.divider()

    # --------------------------------------------------
    # DEBT REPAYMENT INPUTS
    # --------------------------------------------------

    st.subheader("💳 Debt Repayment Planner")

    st.write(
        "Enter your debts to compare Snowball and Avalanche repayment strategies."
    )

    num_debts = st.number_input(
        "How many debts do you have?",
        min_value=1,
        max_value=10,
        value=3,
        step=1,
        key="num_debts",
    )

    debts = []

    default_debt_names = [
        "Credit Card",
        "Personal Loan",
        "Car Loan",
    ]

    for i in range(int(num_debts)):

        default_name = (
            default_debt_names[i]
            if i < len(default_debt_names)
            else f"Debt {i + 1}"
        )

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "Debt name",
                value=default_name,
                key=f"debt_name_v2_{i}",
            )

            balance = st.number_input(
                "Outstanding balance",
                min_value=0.01,
                value=10000.0,
                step=500.0,
                key=f"debt_balance_{i}",
            )

        with col2:
            interest_rate = st.number_input(
                "Annual interest rate (%)",
                min_value=0.0,
                value=12.0,
                step=0.5,
                key=f"debt_rate_{i}",
            )

            minimum_payment = st.number_input(
                "Monthly minimum payment",
                min_value=0.01,
                value=500.0,
                step=50.0,
                key=f"debt_minimum_{i}",
            )

        cleaned_name = name.strip() or default_name

        debts.append({
            "name": cleaned_name,
            "balance": balance,
            "interest_rate": interest_rate,
            "minimum_payment": minimum_payment,
        })

        # Display the current name after reading the input.
        st.markdown(f"**Current debt: {cleaned_name}**")

    st.divider()

    extra_payment = st.number_input(
        "Extra monthly payment",
        min_value=0.0,
        value=1000.0,
        step=100.0,
        key="extra_payment",
    )

    goal = st.selectbox(
        "Choose your repayment goal",
        options=["save_interest", "quick_wins", "balanced"],
        format_func=lambda x: {
            "save_interest": "Save maximum interest",
            "quick_wins": "Pay off smaller debts first",
            "balanced": "Balance interest savings and motivation",
        }[x],
        key="repayment_goal",
    )

    st.divider()

    # --------------------------------------------------
    # INPUT CHANGE DETECTION
    # --------------------------------------------------

    current_signature = _create_input_signature(
        debts,
        extra_payment,
        goal,
    )

    saved_signature = st.session_state.get(
        "debt_comparison_signature"
    )

    comparison_is_current = (
        "debt_comparison" in st.session_state
        and saved_signature == current_signature
    )

    # --------------------------------------------------
    # CALCULATE COMPARISON
    # --------------------------------------------------

    if st.button(
        "Compare Repayment Strategies",
        type="primary",
        key="compare_repayment_strategies",
    ):

        try:
            debt_names = [
                debt["name"].casefold()
                for debt in debts
            ]

            if any(not name.strip() for name in debt_names):
                raise ValueError("Debt names cannot be empty.")

            if len(debt_names) != len(set(debt_names)):
                raise ValueError(
                    "Each debt must have a unique name."
                )

            comparison = compare_repayment_strategies(
                debts=debts,
                extra_payment=extra_payment,
                goal=goal,
            )

            st.session_state["debt_comparison"] = comparison

            st.session_state["debt_inputs"] = debts

            st.session_state["debt_comparison_signature"] = (
                current_signature
            )

            st.session_state["debt_progress_month"] = 0

            comparison_is_current = True

            st.success("Repayment comparison completed!")

        except (ValueError, RuntimeError) as e:
            st.error(
                f"Unable to calculate repayment plan: {e}"
            )
            return

    # --------------------------------------------------
    # DISPLAY PREVIOUS COMPARISON ONLY IF INPUTS MATCH
    # --------------------------------------------------

    if not comparison_is_current:

        if "debt_comparison" in st.session_state:
            st.info(
                "Your debt inputs have changed. "
                "Click Compare Repayment Strategies to update "
                "the repayment results."
            )

        return

    comparison = st.session_state["debt_comparison"]

    debts = st.session_state["debt_inputs"]

    snowball = comparison["snowball"]

    avalanche = comparison["avalanche"]

    # --------------------------------------------------
    # STRATEGY COMPARISON
    # --------------------------------------------------

    st.subheader("📊 Repayment Strategy Comparison")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### ❄️ Snowball")

        st.metric(
            "Total Interest",
            f"{snowball['total_interest']:,.2f}",
        )

        st.metric(
            "Total Repayment",
            f"{snowball['total_repayment']:,.2f}",
        )

        st.metric(
            "Months to Pay Off",
            snowball["months_to_payoff"],
        )

    with col2:

        st.markdown("### 🏔️ Avalanche")

        st.metric(
            "Total Interest",
            f"{avalanche['total_interest']:,.2f}",
            delta=(
                f"{avalanche['total_interest'] - snowball['total_interest']:,.2f}"
            ),
            delta_color="inverse",
        )

        st.metric(
            "Total Repayment",
            f"{avalanche['total_repayment']:,.2f}",
        )

        st.metric(
            "Months to Pay Off",
            avalanche["months_to_payoff"],
        )

    st.divider()

    # --------------------------------------------------
    # RECOMMENDED STRATEGY
    # --------------------------------------------------

    st.subheader("🏆 Recommended Strategy")

    if comparison["recommended_strategy"] == "avalanche":

        st.success(
            f"Recommended: Avalanche. "
            f"{comparison['recommendation_reason']}"
        )

    elif comparison["recommended_strategy"] == "snowball":

        st.success(
            f"Recommended: Snowball. "
            f"{comparison['recommendation_reason']}"
        )

    else:

        st.info(comparison["recommendation_reason"])

    st.metric(
        "Potential Interest Savings",
        f"{comparison['interest_saved']:,.2f}",
    )

    st.divider()

    # --------------------------------------------------
    # MONTHLY PAYOFF CHART
    # --------------------------------------------------

    st.subheader("📉 Monthly Debt Payoff Comparison")

    initial_balance = sum(
        debt["balance"] for debt in debts
    )

    chart_rows = [
        {
            "Month": 0,
            "Strategy": "Snowball",
            "Remaining Balance": initial_balance,
        },
        {
            "Month": 0,
            "Strategy": "Avalanche",
            "Remaining Balance": initial_balance,
        },
    ]

    for item in snowball["monthly_schedule"]:

        chart_rows.append({
            "Month": item["month"],
            "Strategy": "Snowball",
            "Remaining Balance": item["remaining_balance"],
        })

    for item in avalanche["monthly_schedule"]:

        chart_rows.append({
            "Month": item["month"],
            "Strategy": "Avalanche",
            "Remaining Balance": item["remaining_balance"],
        })

    chart_df = pd.DataFrame(chart_rows)

    fig = px.line(
        chart_df,
        x="Month",
        y="Remaining Balance",
        color="Strategy",
        line_dash="Strategy",
        markers=True,
        title="Snowball vs Avalanche",
        labels={
            "Month": "Month",
            "Remaining Balance": "Outstanding Debt",
            "Strategy": "Repayment Strategy",
        },
        color_discrete_map={
            "Snowball": "#1685D1",
            "Avalanche": "#16A085",
        },
    )

    fig.update_layout(
        template="plotly_white",
        height=450,
        hovermode="x unified",
        legend_title_text="Repayment Strategy",
        margin=dict(l=20, r=20, t=65, b=20),
        yaxis=dict(
            tickformat=",.0f",
            rangemode="tozero",
            title="Outstanding Debt",
        ),
        xaxis=dict(
            dtick=1,
            title="Month",
            tickmode="linear",
            rangemode="tozero",
        ),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "displaylogo": False,
        },
    )

    st.divider()

    # --------------------------------------------------
    # INDIVIDUAL DEBT PAYOFF BREAKDOWN
    # --------------------------------------------------

    st.subheader("📋 Individual Debt Payoff Breakdown")

    payoff_rows = []

    try:

        for debt in debts:

            debt_name = debt["name"]

            snowball_paid_month = next(
                (
                    item["month"]
                    for item in snowball["monthly_schedule"]
                    if _get_debt_balance(
                        item["debts"],
                        debt_name,
                    ) <= 0.005
                ),
                None,
            )

            avalanche_paid_month = next(
                (
                    item["month"]
                    for item in avalanche["monthly_schedule"]
                    if _get_debt_balance(
                        item["debts"],
                        debt_name,
                    ) <= 0.005
                ),
                None,
            )

            payoff_rows.append({
                "Debt": debt_name,
                "Snowball": (
                    f"Month {snowball_paid_month}"
                    if snowball_paid_month is not None
                    else "Not paid off"
                ),
                "Avalanche": (
                    f"Month {avalanche_paid_month}"
                    if avalanche_paid_month is not None
                    else "Not paid off"
                ),
            })

    except (ValueError, KeyError, TypeError) as e:

        st.error(f"Unable to display payoff breakdown: {e}")
        return

    st.table(pd.DataFrame(payoff_rows))

    st.divider()

    # --------------------------------------------------
    # DEBT REPAYMENT PROGRESS TRACKER
    # --------------------------------------------------

    st.subheader("📈 Debt Repayment Progress Tracker")

    max_months = max(
        snowball["months_to_payoff"],
        avalanche["months_to_payoff"],
    )

    selected_month = st.slider(
        "Select a month to view repayment progress",
        min_value=0,
        max_value=max_months,
        value=0,
        step=1,
        key="debt_progress_month",
    )

    def balances_at_month(result, month):

        if month == 0:

            return {
                debt["name"]: debt["balance"]
                for debt in debts
            }

        return result["monthly_schedule"][month - 1]["debts"]

    try:

        snowball_balances = balances_at_month(
            snowball,
            selected_month,
        )

        avalanche_balances = balances_at_month(
            avalanche,
            selected_month,
        )

        for debt in debts:

            debt_name = debt["name"]

            original_balance = debt["balance"]

            snowball_remaining = _get_debt_balance(
                snowball_balances,
                debt_name,
            )

            avalanche_remaining = _get_debt_balance(
                avalanche_balances,
                debt_name,
            )

            snowball_progress = max(
                0.0,
                min(
                    1.0,
                    (original_balance - snowball_remaining)
                    / original_balance,
                ),
            )

            avalanche_progress = max(
                0.0,
                min(
                    1.0,
                    (original_balance - avalanche_remaining)
                    / original_balance,
                ),
            )

            st.markdown(f"**{debt_name}**")

            progress_col1, progress_col2 = st.columns(2)

            with progress_col1:

                st.caption("❄️ Snowball")

                st.progress(snowball_progress)

                st.write(
                    f"{snowball_progress * 100:.1f}% balance reduced"
                )

                st.caption(
                    f"Remaining: {snowball_remaining:,.2f}"
                )

            with progress_col2:

                st.caption("🏔️ Avalanche")

                st.progress(avalanche_progress)

                st.write(
                    f"{avalanche_progress * 100:.1f}% balance reduced"
                )

                st.caption(
                    f"Remaining: {avalanche_remaining:,.2f}"
                )

    except (ValueError, KeyError, TypeError) as e:

        st.error(f"Unable to display repayment progress: {e}")
        return

    st.divider()

    # --------------------------------------------------
    # CSV REPAYMENT REPORT
    # --------------------------------------------------

    st.subheader("📥 Download Repayment Report")

    report_rows = []

    # Include month-zero starting balances.
    for strategy_name in ["Snowball", "Avalanche"]:

        initial_row = {
            "Strategy": strategy_name,
            "Month": 0,
            "Interest Paid": 0.0,
            "Remaining Balance": initial_balance,
        }

        for debt in debts:

            initial_row[
                f"{debt['name']} Remaining"
            ] = debt["balance"]

        report_rows.append(initial_row)

    # Add the monthly repayment schedules.
    for strategy_name, result in [
        ("Snowball", snowball),
        ("Avalanche", avalanche),
    ]:

        for item in result["monthly_schedule"]:

            row = {
                "Strategy": strategy_name,
                "Month": item["month"],
                "Interest Paid": item["interest_paid"],
                "Remaining Balance": item["remaining_balance"],
            }

            for debt in debts:

                debt_name = debt["name"]

                row[
                    f"{debt_name} Remaining"
                ] = _get_debt_balance(
                    item["debts"],
                    debt_name,
                )

            report_rows.append(row)

    report_df = pd.DataFrame(report_rows)

    csv_data = report_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Repayment Schedule (CSV)",
        data=csv_data,
        file_name="FinGuide_Debt_Repayment_Report.csv",
        mime="text/csv",
        type="primary",
        key="debt_repayment_csv_download",
    )
