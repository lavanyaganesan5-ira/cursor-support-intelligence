from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from data.engineers import get_engineers
from data.tickets import get_tickets
from utils.router import engineer_utilization, format_wait_time, route_next_ticket


def ensure_routing_state() -> None:
    if "tickets" not in st.session_state:
        st.session_state.tickets = get_tickets()
    if "engineers" not in st.session_state:
        st.session_state.engineers = get_engineers()


def tickets_table() -> pd.DataFrame:
    rows = []
    for ticket in st.session_state.tickets:
        rows.append(
            {
                "Ticket ID": ticket["ticket_id"],
                "Description": ticket["description"],
                "Category": ticket["category"],
                "Priority": ticket["priority"],
                "Sentiment": ticket["sentiment"],
                "Wait Time": format_wait_time(ticket["wait_minutes"]),
                "Assigned Engineer": ticket["assigned_engineer"] or "Unassigned",
                "Status": ticket["status"],
            }
        )
    return pd.DataFrame(rows)


def engineers_table() -> pd.DataFrame:
    rows = []
    for engineer in st.session_state.engineers:
        utilization = engineer_utilization(engineer)
        rows.append(
            {
                "Engineer": engineer["name"],
                "Specialty": ", ".join(engineer["specialties"]),
                "Load": engineer["current_load"],
                "Capacity": engineer["capacity"],
                "Utilization": utilization,
                "Timezone": engineer["timezone"],
            }
        )
    return pd.DataFrame(rows)


ensure_routing_state()

st.title("🧭 Smart Routing Engine")
st.caption("Prioritize urgent Cursor customer issues and assign them by skill match plus capacity.")

left, right = st.columns([1, 1])
with left:
    if st.button("Route Ticket", type="primary"):
        (
            st.session_state.tickets,
            st.session_state.engineers,
            routed_ticket,
            reason,
        ) = route_next_ticket(st.session_state.tickets, st.session_state.engineers)
        if routed_ticket:
            st.success(reason)
        else:
            st.warning(reason)

with right:
    if st.button("Reset demo queue"):
        st.session_state.tickets = get_tickets()
        st.session_state.engineers = get_engineers()
        st.success("Routing demo state reset.")

tickets_df = tickets_table()
engineers_df = engineers_table()

metric_cols = st.columns(4)
metric_cols[0].metric("Total tickets", len(tickets_df))
metric_cols[1].metric(
    "Unassigned",
    int((tickets_df["Assigned Engineer"] == "Unassigned").sum()),
)
metric_cols[2].metric("Open P0/P1", int(tickets_df["Priority"].isin(["P0", "P1"]).sum()))
metric_cols[3].metric(
    "Avg wait",
    format_wait_time(
        int(sum(ticket["wait_minutes"] for ticket in st.session_state.tickets) / len(st.session_state.tickets))
    ),
)

st.subheader("Ticket Queue")
st.dataframe(tickets_df, hide_index=True, use_container_width=True, height=560)

st.subheader("Engineer Capacity")
capacity_fig = px.bar(
    engineers_df,
    x="Engineer",
    y=["Load", "Capacity"],
    barmode="group",
    text_auto=True,
    template="plotly_dark",
    title="Current load vs capacity",
)
capacity_fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(capacity_fig, use_container_width=True)

st.dataframe(
    engineers_df.assign(Utilization=lambda df: (df["Utilization"] * 100).round(0).astype(int).astype(str) + "%"),
    hide_index=True,
    use_container_width=True,
)

st.info(
    "Routing policy: unassigned P0/P1 tickets are considered before lower priorities; "
    "ties are broken by longest wait time; an engineer must match the ticket category and have open capacity."
)
