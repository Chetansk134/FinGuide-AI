
"""FinGuide AI - Streamlit application entry point.

The UI is split into page modules. Core RAG, agent and financial logic
remain in the src package.
"""

import streamlit as st

from common import init_state, html
from styles import CSS
from layout import render_sidebar, render_hero
from ui_pages.assistant import render_assistant
from ui_pages.dti_calculator import render_dti
from ui_pages.financial_insights import render_insights
from ui_pages.health_dashboard import render_financial_health_dashboard
from ui_pages.evaluation_dashboard import render_evaluation_dashboard
from ui_pages.personalized_action_plan import render_personalized_action_plan


def main() -> None:
    st.set_page_config(
        page_title="FinGuide AI | Financial Assistant",
        page_icon="💰",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_state()
    st.markdown(CSS, unsafe_allow_html=True)

    page = render_sidebar()
    render_hero()

    page_renderers = {
        "Financial Assistant": render_assistant,
        "DTI Calculator": render_dti,
        "Financial Insights": render_insights,
        "Financial Health Dashboard": render_financial_health_dashboard,
        "Evaluation Dashboard": render_evaluation_dashboard,
        "Personalized Action Plan": render_personalized_action_plan,
    }

    renderer = page_renderers.get(page)

    if renderer is None:
        st.error(f"Unknown page selected: {page}")
        return

    renderer()

    html(
        '<div class="disclaimer">Educational support only. '
        'Not a substitute for professional financial advice.</div>'
    )


if __name__ == "__main__":
    main()
