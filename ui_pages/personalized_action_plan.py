
"""UI page: Personalized Financial Action Plan."""

import hashlib
import logging
import math

import pandas as pd
import plotly.express as px

from common import html, st
from src.personalized_planner import generate_action_plan
from src.goal_tracker import (
    init_goal_tracker,
    save_goal_progress,
    get_goal_history,
    get_latest_goal_progress,
)


logger = logging.getLogger(__name__)


def create_goal_id(title: str, unit: str) -> str:
    """Generate a stable ID for a goal."""

    raw_id = f"{title.strip().lower()}_{unit.strip().lower()}"

    return hashlib.sha256(
        raw_id.encode("utf-8")
    ).hexdigest()[:16]


def create_target_key(target: float) -> str:
    """Generate a short identifier for the current target."""

    return hashlib.sha256(
        format(target, ".8g").encode("utf-8")
    ).hexdigest()[:8]


def validate_financial_inputs(financial_data: dict) -> dict:
    """Validate and convert financial inputs into finite nonnegative floats."""

    validated_data = {}

    for field, value in financial_data.items():

        if isinstance(value, bool):
            raise ValueError(
                f"{field.replace('_', ' ').capitalize()} "
                "must be a valid amount."
            )

        try:
            numeric_value = float(value)

        except (TypeError, ValueError, OverflowError):
            raise ValueError(
                f"{field.replace('_', ' ').capitalize()} "
                "must be a valid number."
            )

        if not math.isfinite(numeric_value):
            raise ValueError(
                f"{field.replace('_', ' ').capitalize()} "
                "must be a finite amount."
            )

        if numeric_value < 0:
            raise ValueError(
                f"{field.replace('_', ' ').capitalize()} "
                "cannot be negative."
            )

        validated_data[field] = numeric_value

    return validated_data


def calculate_progress(achieved: float, target: float) -> float:
    """Calculate progress percentage safely."""

    if target <= 0:
        return 100.0

    return min(max(achieved / target, 0.0), 1.0) * 100


def render_goal_history(
    goal_id: str,
    symbol: str,
    unit: str = "",
) -> None:
    """Display saved goal progress history and its chart."""

    try:
        history = get_goal_history(goal_id)

    except Exception:
        logger.exception(
            "Unable to retrieve history for goal %s.",
            goal_id
        )
        st.warning("Unable to load progress history.")
        return

    if not history:
        st.caption("No saved progress history yet.")
        return

    with st.expander(
        f"View progress history ({len(history)} records)",
        expanded=False,
    ):

        history_df = pd.DataFrame(history)

        history_df["recorded_at"] = pd.to_datetime(
            history_df["recorded_at"],
            utc=True,
            errors="coerce",
        )

        history_df["achieved"] = pd.to_numeric(
            history_df["achieved"],
            errors="coerce",
        )

        history_df["target"] = pd.to_numeric(
            history_df["target"],
            errors="coerce",
        )

        history_df = history_df.dropna(
            subset=["recorded_at", "achieved", "target"]
        )

        if history_df.empty:
            st.info("No valid progress records are available.")
            return

        if unit == "current debt balance":
            # Achieved stores the outstanding debt balance.
            history_df["progress_percentage"] = history_df.apply(
                lambda row: calculate_progress(
                    max(row["target"] - row["achieved"], 0.0),
                    row["target"],
                ),
                axis=1,
            )
        else:
            history_df["progress_percentage"] = history_df.apply(
                lambda row: calculate_progress(
                    row["achieved"],
                    row["target"],
                ),
                axis=1,
            )

        st.dataframe(
            history_df[
                [
                    "recorded_at",
                    "achieved",
                    "target",
                    "progress_percentage",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        fig = px.line(
            history_df,
            x="recorded_at",
            y="achieved",
            markers=True,
            title=(
                "Outstanding Debt Balance Over Time"
                if unit == "current debt balance"
                else "Goal Progress Over Time"
            ),
            labels={
                "recorded_at": "Date",
                "achieved": (
                    f"Outstanding balance ({symbol})"
                    if unit == "current debt balance"
                    else f"Achieved ({symbol})"
                ),
            },
        )

        fig.update_layout(
            height=350,
            hovermode="x unified",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )


def render_personalized_action_plan() -> None:
    """Generate an action plan and persist goal progress in SQLite."""

    # Step 1: Initialize database
    try:
        init_goal_tracker()

    except Exception:
        logger.exception("Unable to initialize the goal tracker.")
        st.error(
            "Unable to initialize financial goal tracking. "
            "Please try again."
        )
        return

    # Step 2: Improve button visibility
    st.markdown(
        """
        <style>
        div.stButton > button {
            background-color: #0f766e !important;
            color: #ffffff !important;
            border: 1px solid #0f766e !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }

        div.stButton > button:hover {
            background-color: #115e59 !important;
            color: #ffffff !important;
            border-color: #115e59 !important;
        }

        div.stButton > button:disabled {
            background-color: #64748b !important;
            color: #ffffff !important;
            opacity: 0.7 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Step 3: Page heading
    html(
        '<div class="page-title">Personalized Action Plan</div>'
        '<div class="page-desc">'
        'Understand your financial position and get practical steps '
        'to improve your financial health.'
        '</div>'
    )

    # Step 4: Read financial inputs from the Health Dashboard
    financial_data = {
        "gross_income": st.session_state.get(
            "health_gross_income", 0.0
        ),
        "take_home_income": st.session_state.get(
            "health_take_home_income", 0.0
        ),
        "debt_payments": st.session_state.get(
            "health_monthly_debt", 0.0
        ),
        "housing": st.session_state.get(
            "health_housing", 0.0
        ),
        "food": st.session_state.get(
            "health_groceries", 0.0
        ),
        "transportation": st.session_state.get(
            "health_transportation", 0.0
        ),
        "utilities": st.session_state.get(
            "health_utilities", 0.0
        ),
        "other_expenses": st.session_state.get(
            "health_other_expenses", 0.0
        ),
        "starting_debt": st.session_state.get(
            "health_original_debt", 0.0
        ),
        "current_debt": st.session_state.get(
            "health_current_debt", 0.0
        ),
    }

    symbol = st.session_state.get("health_currency", "₹")

    if not isinstance(symbol, str) or not symbol.strip():
        symbol = "₹"

    # Step 5: Validate financial information
    try:
        financial_data = validate_financial_inputs(
            financial_data
        )

    except ValueError as error:
        st.error(f"Invalid financial information: {error}")
        return

    if financial_data["gross_income"] == 0:
        st.info(
            "Enter your financial details in the Financial Health "
            "Dashboard before generating your action plan."
        )
        return

    if (
        financial_data["take_home_income"]
        > financial_data["gross_income"]
    ):
        st.error(
            "Take-home income is higher than gross income. "
            "Please correct the figures in the Financial Health "
            "Dashboard before generating your action plan."
        )
        return

    # Step 6: Generate the personalized plan
    try:
        plan = generate_action_plan(financial_data)

    except (ValueError, TypeError) as error:
        st.error(
            f"Unable to generate your action plan: {error}"
        )
        return

    except Exception:
        logger.exception(
            "Failed to generate personalized action plan."
        )
        st.error(
            "Something went wrong while generating your action plan."
        )
        return

    summary = plan["financial_summary"]

    # Step 7: Financial snapshot
    st.divider()
    st.subheader("Your financial snapshot")

    metric_cols = st.columns(4)

    metric_cols[0].metric(
        "Monthly income",
        f"{symbol}{summary['monthly_income']:,.2f}",
    )

    metric_cols[1].metric(
        "Monthly obligations",
        f"{symbol}{summary['monthly_obligations']:,.2f}",
    )

    metric_cols[2].metric(
        "DTI ratio",
        (
            f"{summary['dti_ratio']:.1f}%"
            if summary["dti_ratio"] is not None
            else "N/A"
        ),
    )

    cash_flow = summary["cash_flow"]

    cash_status = (
        "Surplus" if cash_flow > 0
        else "Deficit" if cash_flow < 0
        else "Break-even"
    )

    cash_delta_color = (
        "normal" if cash_flow > 0
        else "inverse" if cash_flow < 0
        else "off"
    )

    metric_cols[3].metric(
        "Remaining cash flow",
        f"{symbol}{cash_flow:,.2f}",
        delta=cash_status,
        delta_color=cash_delta_color,
    )

    # Step 8: Priority actions
    st.divider()
    st.subheader("Your priority actions")

    priority_actions = plan.get("priority_actions", [])

    if not priority_actions:
        st.info("No priority actions were generated.")

    for index, action in enumerate(
        priority_actions,
        start=1,
    ):

        with st.container(border=True):

            st.markdown(
                f"**{index}. {action['title']}**"
            )

            if action["priority"] == "High":
                st.error(
                    f"Priority: {action['priority']}"
                )
            else:
                st.info(
                    f"Priority: {action['priority']}"
                )

            st.write(action["description"])

    # Step 9: Measurable financial goals
    st.divider()
    st.subheader("Measurable Financial Goals")

    measurable_goals = plan.get(
        "measurable_goals", []
    )

    if not measurable_goals:
        st.caption(
            "No measurable goals were generated for these inputs."
        )

    for index, goal in enumerate(
        measurable_goals,
        start=1,
    ):

        title = goal["title"]
        unit = goal["unit"]

        try:
            target = float(goal["target"])

            if not math.isfinite(target) or target < 0:
                raise ValueError("Invalid goal target.")

        except (TypeError, ValueError, OverflowError):
            logger.warning(
                "Skipping invalid goal target: %s",
                title,
            )
            st.warning(
                f"Unable to display the goal '{title}' "
                "because its target is invalid."
            )
            continue

        goal_id = create_goal_id(title, unit)

        # Debt uses the original debt as its fixed baseline.
        debt_baseline = (
            financial_data["starting_debt"]
            if financial_data["starting_debt"] > 0
            else target
        )

        tracking_target = (
            debt_baseline
            if unit == "current debt balance"
            else target
        )

        target_key = create_target_key(tracking_target)

        input_key = f"goal_input_{goal_id}_{target_key}"
        completed_key = f"goal_completed_{goal_id}_{target_key}"

        # Step 10: Load latest saved progress
        try:
            latest = get_latest_goal_progress(goal_id)

        except Exception:
            logger.exception(
                "Unable to retrieve latest progress for %s.",
                title
            )
            st.error(
                f"Unable to load saved progress for '{title}'."
            )
            continue

        saved_achieved = 0.0

        if latest:
            try:
                saved_achieved = float(latest["achieved"])

                if (
                    not math.isfinite(saved_achieved)
                    or saved_achieved < 0
                ):
                    saved_achieved = 0.0

            except (TypeError, ValueError, OverflowError):
                saved_achieved = 0.0

        if unit != "current debt balance":
            saved_achieved = min(saved_achieved, target)

        with st.container(border=True):

            st.markdown(
                f"**{index}. {title}**"
            )

            st.write(goal["description"])

            if unit == "current debt balance":
                st.caption(
                    f"Starting debt baseline: "
                    f"{symbol}{debt_baseline:,.2f} | "
                    f"Timeframe: {goal['timeframe']}"
                )
            else:
                st.caption(
                    f"Target: {symbol}{target:,.2f} | "
                    f"Timeframe: {goal['timeframe']}"
                )

            # Step 11: Debt balance tracking
            if unit == "current debt balance":

                if input_key not in st.session_state:
                    st.session_state[input_key] = (
                        saved_achieved
                        if latest
                        else financial_data["current_debt"]
                    )

                try:
                    current_balance = float(
                        st.session_state[input_key]
                    )

                    if (
                        not math.isfinite(current_balance)
                        or current_balance < 0
                    ):
                        current_balance = financial_data["current_debt"]

                except (TypeError, ValueError, OverflowError):
                    current_balance = financial_data["current_debt"]

                st.session_state[input_key] = current_balance

                st.number_input(
                    "Current outstanding debt balance",
                    min_value=0.0,
                    step=500.0,
                    format="%.2f",
                    key=input_key,
                    help=(
                        "Enter your latest total outstanding debt balance. "
                        "Save it to compare with your previous recorded balance."
                    ),
                )

                achieved = float(st.session_state[input_key])

                previous_balance = (
                    saved_achieved if latest else None
                )

                reduction_from_baseline = max(
                    debt_baseline - achieved,
                    0.0,
                )

                progress = calculate_progress(
                    reduction_from_baseline,
                    debt_baseline,
                )

                # FIX: Show baseline progress separately from saved history.
                if previous_balance is None:

                    st.info(
                        f"Your current balance is {symbol}{achieved:,.2f}. "
                        f"Compared with your starting baseline of "
                        f"{symbol}{debt_baseline:,.2f}, you have reduced "
                        f"your debt by {symbol}{reduction_from_baseline:,.2f} "
                        f"({progress:.1f}%). "
                        "No previous monthly record has been saved yet. "
                        "Save this balance to begin tracking monthly changes."
                    )

                else:
                    change = previous_balance - achieved

                    if change > 0:
                        st.success(
                            f"Debt decreased by {symbol}{change:,.2f} "
                            "since your previous saved record."
                        )

                    elif change < 0:
                        st.warning(
                            f"Debt increased by {symbol}{abs(change):,.2f} "
                            "since your previous saved record."
                        )

                    else:
                        st.info(
                            "Your debt balance is unchanged "
                            "since the previous saved record."
                        )

                if achieved <= 0:
                    st.success(
                        "You have reached a zero outstanding debt balance."
                    )

                elif achieved > debt_baseline:
                    st.warning(
                        f"Your balance is {symbol}"
                        f"{achieved - debt_baseline:,.2f} "
                        "above the starting debt baseline."
                    )

                st.progress(int(progress))

                st.write(
                    f"Debt reduction progress: {progress:.1f}% "
                    f"({symbol}{reduction_from_baseline:,.2f} reduced)"
                )

                st.caption(
                    f"Current balance: {symbol}{achieved:,.2f} | "
                    f"Remaining debt: {symbol}{achieved:,.2f}"
                )

            # Step 12: Partial progress for savings/deficit goals
            elif unit in (
                "monthly currency reduction",
                "monthly savings",
            ):

                if input_key not in st.session_state:
                    st.session_state[input_key] = saved_achieved

                try:
                    current_value = float(
                        st.session_state[input_key]
                    )

                    if (
                        not math.isfinite(current_value)
                        or current_value < 0
                    ):
                        current_value = 0.0

                except (TypeError, ValueError, OverflowError):
                    current_value = 0.0

                st.session_state[input_key] = min(
                    current_value,
                    target,
                )

                if target > 0:

                    st.number_input(
                        "Amount achieved",
                        min_value=0.0,
                        max_value=target,
                        step=1.0,
                        format="%.2f",
                        key=input_key,
                        help=(
                            "Enter the amount you have achieved "
                            "toward this financial goal."
                        ),
                    )

                    achieved = float(
                        st.session_state[input_key]
                    )

                else:
                    achieved = 0.0
                    st.success(
                        "No reduction is required for this goal."
                    )

            else:

                if completed_key not in st.session_state:
                    st.session_state[completed_key] = (
                        saved_achieved >= target
                        if target > 0
                        else True
                    )

                st.checkbox(
                    "Mark this goal as completed",
                    key=completed_key,
                )

                achieved = (
                    target
                    if st.session_state[completed_key]
                    else 0.0
                )

            # Step 13: Display progress for other goals
            if unit != "current debt balance":

                progress = calculate_progress(
                    achieved,
                    target,
                )

                st.progress(int(progress))

                st.write(
                    f"Progress: {progress:.1f}% "
                    f"({symbol}{achieved:,.2f} achieved)"
                )

                if progress >= 100:
                    st.success("Goal completed!")

                else:
                    st.caption(
                        f"Remaining: "
                        f"{symbol}{max(target - achieved, 0):,.2f}"
                    )

            # Step 14: Save progress
            if st.button(
                "Save Progress",
                key=f"save_{goal_id}_{target_key}",
                type="primary",
            ):

                try:
                    save_goal_progress(
                        goal_id=goal_id,
                        goal_title=title,
                        target=tracking_target,
                        achieved=achieved,
                        unit=unit,
                    )

                    st.success(
                        "Progress saved successfully!"
                    )

                    st.rerun()

                except (ValueError, TypeError) as error:
                    st.error(
                        f"Unable to save progress: {error}"
                    )

                except Exception:
                    logger.exception(
                        "Failed to save goal progress."
                    )

                    st.error(
                        "Something went wrong while saving progress."
                    )

            # Step 15: Display saved history
            render_goal_history(
                goal_id,
                symbol,
                unit,
            )

            st.caption(
                f"Measurement: {unit}"
            )

    # Step 16: Short-term and long-term goals
    st.divider()

    st.subheader("Short-term goals")

    short_term_goals = plan.get(
        "short_term_goals", []
    )

    if short_term_goals:
        for goal in short_term_goals:
            st.markdown(f"- {goal}")

    else:
        st.caption("No short-term goals available.")

    st.subheader("Long-term goals")

    long_term_goals = plan.get(
        "long_term_goals", []
    )

    if long_term_goals:
        for goal in long_term_goals:
            st.markdown(f"- {goal}")

    else:
        st.caption("No long-term goals available.")

    # Step 17: Educational disclaimer
    st.caption(
        "These recommendations are generated from the financial "
        "figures you provide. They are educational suggestions, "
        "not a guarantee of financial outcomes."
    )

    # Step 18: Warn about increasing debt
    if (
        financial_data["starting_debt"] > 0
        and financial_data["current_debt"]
        > financial_data["starting_debt"]
    ):

        st.warning(
            "Your current debt exceeds your starting debt. "
            "The action plan includes a recommendation to review "
            "your increasing debt balance."
        )
