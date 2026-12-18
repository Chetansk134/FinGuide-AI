"""UI page: Assistant."""

from common import SUGGESTIONS, get_answer, html, queue_question, st

def render_assistant() -> None:
    html('<div class="page-title">Financial Assistant</div>'
         '<div class="page-desc">Ask about debt, credit reports or DTI. '
         'Answers come from the knowledge base.</div>')

    typed = st.chat_input("Ask about debt, credit reports or DTI...")
    question = (st.session_state.pending_question or typed or "").strip()
    st.session_state.pending_question = None

    if question:
        st.session_state.messages.append({"role": "user", "content": question})

    if not st.session_state.messages:
        st.markdown("##### Try asking")
        with st.container(key="suggestions"):
            cols = st.columns(2)
            for i, text in enumerate(SUGGESTIONS):
                cols[i % 2].button(
                    text, key=f"sugg_{i}", use_container_width=True,
                    on_click=queue_question, args=(text,),
                )
    else:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    if question:
        with st.chat_message("assistant"):
            with st.spinner("FinGuide AI is thinking..."):
                answer = get_answer(question)
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
