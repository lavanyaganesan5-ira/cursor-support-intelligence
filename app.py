import streamlit as st

from data.engineers import get_engineers
from data.tickets import get_tickets


def initialize_session_state() -> None:
    """Seed shared demo state used across the multipage app."""
    if "tickets" not in st.session_state:
        st.session_state.tickets = get_tickets()
    if "engineers" not in st.session_state:
        st.session_state.engineers = get_engineers()
    if "runbooks" not in st.session_state:
        st.session_state.runbooks = []
    if "kb_messages" not in st.session_state:
        st.session_state.kb_messages = []
    if "knowledge_gaps" not in st.session_state:
        st.session_state.knowledge_gaps = []


def apply_dark_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --cursor-bg: #07111f;
            --cursor-panel: rgba(15, 23, 42, 0.88);
            --cursor-panel-strong: #0f172a;
            --cursor-border: rgba(148, 163, 184, 0.22);
            --cursor-text: #e5eefb;
            --cursor-muted: #94a3b8;
            --cursor-accent: #7c3aed;
            --cursor-accent-2: #06b6d4;
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(124, 58, 237, 0.18), transparent 32rem),
                radial-gradient(circle at top right, rgba(6, 182, 212, 0.14), transparent 28rem),
                var(--cursor-bg);
            color: var(--cursor-text);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0f172a 0%, #111827 100%);
            border-right: 1px solid var(--cursor-border);
        }

        [data-testid="stSidebar"] * {
            color: var(--cursor-text);
        }

        h1, h2, h3 {
            letter-spacing: -0.03em;
        }

        div[data-testid="stMetric"],
        div[data-testid="stExpander"],
        div[data-testid="stChatMessage"],
        div[data-testid="stDataFrame"] {
            border-color: var(--cursor-border) !important;
        }

        div[data-testid="stMetric"] {
            background: var(--cursor-panel);
            border: 1px solid var(--cursor-border);
            border-radius: 18px;
            padding: 1rem;
            box-shadow: 0 18px 45px rgba(2, 6, 23, 0.24);
        }

        .support-card {
            background: var(--cursor-panel);
            border: 1px solid var(--cursor-border);
            border-radius: 20px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 18px 45px rgba(2, 6, 23, 0.24);
            margin-bottom: 1rem;
        }

        .support-eyebrow {
            color: var(--cursor-accent-2);
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            font-weight: 700;
            margin-bottom: 0.35rem;
        }

        .muted-copy {
            color: var(--cursor-muted);
        }

        .risk-pill,
        .ok-pill,
        .warn-pill {
            border-radius: 999px;
            display: inline-block;
            font-weight: 700;
            padding: 0.22rem 0.65rem;
        }

        .risk-pill {
            background: rgba(239, 68, 68, 0.14);
            color: #fecaca;
            border: 1px solid rgba(239, 68, 68, 0.35);
        }

        .warn-pill {
            background: rgba(245, 158, 11, 0.14);
            color: #fde68a;
            border: 1px solid rgba(245, 158, 11, 0.35);
        }

        .ok-pill {
            background: rgba(34, 197, 94, 0.14);
            color: #bbf7d0;
            border: 1px solid rgba(34, 197, 94, 0.35);
        }

        .stButton > button {
            border-radius: 999px;
            border: 1px solid rgba(124, 58, 237, 0.58);
            background: linear-gradient(90deg, #7c3aed, #06b6d4);
            color: white;
            font-weight: 700;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


st.set_page_config(
    page_title="Cursor Support Intelligence Platform",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize_session_state()
apply_dark_theme()

st.sidebar.markdown("### Cursor Support Intelligence")
st.sidebar.caption("Unified support operations command center")

pages = [
    st.Page("pages/01_ticket_intelligence.py", title="Live Ticket Intelligence", icon="📡"),
    st.Page("pages/02_smart_router.py", title="Smart Routing Engine", icon="🧭"),
    st.Page("pages/03_runbook_generator.py", title="Runbook Generator", icon="📘"),
    st.Page("pages/04_kb_bot.py", title="KB Bot", icon="🤖"),
    st.Page("pages/05_manager_dashboard.py", title="Manager Dashboard", icon="📊"),
]

selected_page = st.navigation(pages, position="sidebar")
selected_page.run()
