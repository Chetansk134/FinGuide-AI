
"""Shared state, constants and small helpers used by Streamlit pages."""

import logging
import math
import re
import uuid

import streamlit as st

from src.agent import ask_fin_guide

logger = logging.getLogger(__name__)

PAGES = [
    "Financial Assistant",
    "DTI Calculator",
    "Financial Insights",
    "Financial Health Dashboard",
    "Evaluation Dashboard",
    "Personalized Action Plan",
]

SUGGESTIONS = [
    "How can I manage my debt?",
    "What is a credit report?",
    "What is a good debt-to-income ratio?",
    "How do I dispute an error on my credit report?",
]

CURRENCIES = {"$": "USD", "₹": "INR", "€": "EUR", "£": "GBP"}

# DTI bands: (upper bound %, label, colour, message)
DTI_BANDS = [
    (
        36,
        "Healthy",
        "#12A37F",
        "Below 36% is a commonly used reference point. "
        "It is not a guarantee of loan approval.",
    ),
    (
        43,
        "Manageable",
        "#E8A317",
        "Between 36% and 43%. Review your debt obligations "
        "and your budget.",
    ),
    (
        float("inf"),
        "High",
        "#D64550",
        "Above 43%. Consider reducing monthly debt "
        "commitments before taking on more.",
    ),
]


def init_state() -> None:
    defaults = {
        "messages": [],
        "thread_id": str(uuid.uuid4()),
        "pending_question": None,
    }

    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def reset_conversation() -> None:
    st.session_state.messages = []
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.pending_question = None


def queue_question(question: str) -> None:
    """Button callback: store the question so the next run answers it."""
    st.session_state.pending_question = question


def html(markup: str) -> None:
    """Render trusted HTML markup."""
    cleaned = "\n".join(
        line.strip()
        for line in markup.splitlines()
        if line.strip()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


def get_answer(question: str) -> str:
    try:
        answer = ask_fin_guide(
            question,
            thread_id=st.session_state.thread_id,
        )
        return answer if isinstance(answer, str) else str(answer)

    except Exception:
        logger.exception("ask_fin_guide failed")
        return (
            "Something went wrong while answering that. "
            "Check your API key and connection, then try again."
        )


def _validate_dti(dti: float) -> float:
    """Validate and normalize a DTI percentage."""
    if isinstance(dti, bool):
        raise ValueError("DTI must be a non-negative finite number.")

    try:
        value = float(dti)
    except (TypeError, ValueError):
        raise ValueError("DTI must be a non-negative finite number.")

    if not math.isfinite(value) or value < 0:
        raise ValueError("DTI must be a non-negative finite number.")

    return value


def dti_band(dti: float):
    """Return the appropriate DTI category."""
    value = _validate_dti(dti)

    if value < 36:
        return DTI_BANDS[0]

    if value <= 43:
        return DTI_BANDS[1]

    return DTI_BANDS[2]


def gauge_svg(dti: float, colour: str) -> str:
    """Generate a half-circle gauge covering 0-60% DTI."""
    value = _validate_dti(dti)

    if not isinstance(colour, str) or not re.fullmatch(
        r"#[0-9A-Fa-f]{6}", colour
    ):
        raise ValueError("Gauge colour must be a valid six-digit hex colour.")

    arc_len = 251.33  # pi * radius(80)
    fill = min(value / 60, 1.0) * arc_len

    return f"""
    <svg viewBox="0 0 200 110" width="260" role="img"
         aria-label="DTI gauge showing {value:.1f} percent">
      <path d="M20 100 A80 80 0 0 1 180 100"
            fill="none" stroke="#E6ECF3" stroke-width="16"
            stroke-linecap="round"/>
      <path d="M20 100 A80 80 0 0 1 180 100"
            fill="none" stroke="{colour}" stroke-width="16"
            stroke-linecap="round"
            stroke-dasharray="{fill:.2f} {arc_len}"/>
    </svg>
    """
