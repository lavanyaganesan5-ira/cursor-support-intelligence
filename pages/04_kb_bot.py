from __future__ import annotations

import html

import streamlit as st

from data.kb_content import KB_SYSTEM_PROMPT
from utils.anthropic_client import anthropic_is_configured, call_anthropic


def estimate_confidence(answer: str | None, error: str | None = None) -> str:
    if error or not answer:
        return "Low"

    normalized = answer.lower()
    low_markers = [
        "i don't know",
        "not enough information",
        "cannot determine",
        "unclear",
        "unsure",
        "unknown",
    ]
    if any(marker in normalized for marker in low_markers):
        return "Low"

    support_signals = ["check", "verify", "collect", "steps", "resolution", "next"]
    if len(answer) > 450 and sum(signal in normalized for signal in support_signals) >= 2:
        return "High"
    return "Medium"


def confidence_badge(confidence: str) -> str:
    if confidence == "High":
        return "<span class='ok-pill'>High confidence</span>"
    if confidence == "Medium":
        return "<span class='warn-pill'>Medium confidence</span>"
    return "<span class='risk-pill'>Low confidence</span>"


if "kb_messages" not in st.session_state:
    st.session_state.kb_messages = []
if "knowledge_gaps" not in st.session_state:
    st.session_state.knowledge_gaps = []

st.title("🤖 KB Bot")
st.caption("Ask Cursor product and support workflow questions grounded in the platform knowledge base.")

if not anthropic_is_configured():
    st.warning("ANTHROPIC_API_KEY is not set. The KB Bot needs it to answer questions.")

for message in st.session_state.kb_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            st.markdown(confidence_badge(message["confidence"]), unsafe_allow_html=True)

question = st.chat_input("Ask about Cursor product behavior, plans, or support resolutions...")
if question:
    st.session_state.kb_messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    user_prompt = (
        "Answer this support engineer question. If the knowledge base is insufficient, "
        "state what is missing and the next best diagnostic action.\n\n"
        f"Question: {question}"
    )
    with st.chat_message("assistant"):
        with st.spinner("Consulting Cursor support knowledge..."):
            answer, error = call_anthropic(
                system_prompt=KB_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                max_tokens=1100,
                temperature=0.2,
            )

        confidence = estimate_confidence(answer, error)
        if error:
            answer = error

        st.markdown(answer)
        st.markdown(confidence_badge(confidence), unsafe_allow_html=True)

    assistant_message = {
        "role": "assistant",
        "content": answer,
        "confidence": confidence,
    }
    st.session_state.kb_messages.append(assistant_message)

    if confidence == "Low":
        st.session_state.knowledge_gaps.insert(
            0,
            {
                "question": question,
                "note": "Low-confidence or unanswered KB Bot response.",
            },
        )

st.divider()
st.subheader("Knowledge Gaps")
if not st.session_state.knowledge_gaps:
    st.markdown(
        """
        <div class="support-card">
            <div class="support-eyebrow">No gaps logged</div>
            Low-confidence or unanswered KB questions will be captured here for documentation follow-up.
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    for gap in st.session_state.knowledge_gaps:
        question = html.escape(gap["question"])
        note = html.escape(gap["note"])
        st.markdown(
            f"""
            <div class="support-card">
                <div class="support-eyebrow">Knowledge Gap</div>
                <strong>{question}</strong><br />
                <span class="muted-copy">{note}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
