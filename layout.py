
"""Shared sidebar and hero layout components."""

import streamlit as st

from common import PAGES, html, reset_conversation


def render_sidebar() -> str:
    with st.sidebar:
        html(
            '<div class="brand">💰 FinGuide AI</div>'
            '<div class="brand-sub">Intelligent financial support assistant</div>'
        )

        st.divider()

        page = st.radio(
            "Navigation",
            PAGES,
            label_visibility="collapsed",
        )

        st.divider()

        st.button(
            "＋ New conversation",
            use_container_width=True,
            on_click=reset_conversation,
        )

        st.divider()

        st.markdown("**About**")

        st.caption(
            "Ask about debt management, credit reports and debt-to-income "
            "ratios, answered from the CFPB documents in the knowledge base."
        )

        st.caption("Powered by Gemini, LangChain and ChromaDB")

    return page


def render_hero() -> None:
    html("""
    <div class="hero">
      <h1>FinGuide AI</h1>
      <p>
        Financial questions, made simple. Get help with debt, credit reports and your DTI ratio
      </p>
      <div class="chips">
        <span class="chip">Debt management</span>
        <span class="chip">Credit reports</span>
        <span class="chip">DTI calculator</span>
      </div>
    </div>
    """)
