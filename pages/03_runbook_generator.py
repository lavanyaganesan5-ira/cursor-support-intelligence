from __future__ import annotations

import streamlit as st

from utils.anthropic_client import anthropic_is_configured, call_anthropic


RUNBOOK_SYSTEM_PROMPT = """
You are a senior Cursor support engineer creating operational runbooks.
Return a practical, structured runbook in Markdown with exactly these sections:

## Problem Statement
## Root Cause
## Step-by-step Resolution
## Prevention / Permanent Fix
## Related Issues

Be concise, specific, and action-oriented. Include diagnostic checks, owner handoff notes,
and customer-facing wording when it helps a support engineer resolve similar cases.
"""


def runbook_title(ticket_text: str) -> str:
    first_line = ticket_text.strip().splitlines()[0]
    return first_line[:90] + ("..." if len(first_line) > 90 else "")


if "runbooks" not in st.session_state:
    st.session_state.runbooks = []

st.title("📘 Runbook Generator")
st.caption("Turn resolved support cases into reusable operational knowledge.")

if not anthropic_is_configured():
    st.warning("ANTHROPIC_API_KEY is not set. Add it to the environment to generate runbooks.")

with st.form("runbook_form"):
    ticket_text = st.text_area(
        "Paste a resolved support ticket",
        height=260,
        placeholder=(
            "Problem: Enterprise users were stuck in an SSO auth loop after Okta login.\n"
            "Resolution: Updated callback URL, cleared stale workspace cookies, and re-synced team domain."
        ),
    )
    submitted = st.form_submit_button("Generate Runbook", type="primary")

if submitted:
    if not ticket_text.strip():
        st.error("Paste a resolved ticket before generating a runbook.")
    else:
        prompt = f"Create a Cursor support runbook from this resolved ticket:\n\n{ticket_text}"
        with st.spinner("Generating structured runbook with Claude Sonnet 4.6..."):
            runbook, error = call_anthropic(
                system_prompt=RUNBOOK_SYSTEM_PROMPT,
                user_prompt=prompt,
                max_tokens=1600,
                temperature=0.15,
            )

        if error:
            st.error(error)
        else:
            saved = {
                "title": runbook_title(ticket_text),
                "source_ticket": ticket_text,
                "content": runbook,
            }
            st.session_state.runbooks.insert(0, saved)
            st.success("Runbook generated and saved to the library.")

if st.session_state.runbooks:
    st.subheader("Latest Runbook")
    with st.container(border=True):
        st.markdown(st.session_state.runbooks[0]["content"])
else:
    st.markdown(
        """
        <div class="support-card">
            <div class="support-eyebrow">No runbooks yet</div>
            Paste a resolved case above to generate the first reusable runbook.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.subheader("Runbook Library")
if not st.session_state.runbooks:
    st.caption("Saved runbooks will appear here for the rest of this Streamlit session.")
else:
    for index, runbook in enumerate(st.session_state.runbooks, start=1):
        with st.expander(f"{index}. {runbook['title']}", expanded=index == 1):
            st.markdown(runbook["content"])
            st.caption("Source ticket")
            st.code(runbook["source_ticket"], language="markdown")
