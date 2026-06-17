from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from data.engineers import get_engineers
from data.tickets import get_tickets
from utils.router import engineer_utilization


def ensure_dashboard_state() -> None:
    if "tickets" not in st.session_state:
        st.session_state.tickets = get_tickets()
    if "engineers" not in st.session_state:
        st.session_state.engineers = get_engineers()
    if "runbooks" not in st.session_state:
        st.session_state.runbooks = []
    if "knowledge_gaps" not in st.session_state:
        st.session_state.knowledge_gaps = []


def ticket_volume_data() -> pd.DataFrame:
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=30)
    volumes = [34 + ((index * 7) % 19) + (index % 4) * 3 for index in range(30)]
    return pd.DataFrame({"Date": dates, "Tickets": volumes})


def weekly_csat_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Week": ["W-5", "W-4", "W-3", "W-2", "W-1", "Current"],
            "CSAT": [4.42, 4.51, 4.47, 4.58, 4.62, 4.55],
        }
    )


def workload_data() -> pd.DataFrame:
    rows = []
    for engineer in st.session_state.engineers:
        utilization = engineer_utilization(engineer)
        rows.append(
            {
                "Engineer": engineer["name"],
                "Load": engineer["current_load"],
                "Capacity": engineer["capacity"],
                "Utilization": round(utilization * 100),
                "Risk": "Burnout risk" if utilization > 0.9 else "Healthy",
            }
        )
    return pd.DataFrame(rows)


ensure_dashboard_state()

st.title("📊 Manager Dashboard")
st.caption("Support health, workload, and weekly operating signals for Cursor support leadership.")

tickets = st.session_state.tickets
open_p0s = sum(
    1
    for ticket in tickets
    if ticket["priority"] == "P0" and ticket["status"] not in {"Resolved", "Closed"}
)

metric_cols = st.columns(4)
metric_cols[0].metric("Total Tickets", len(tickets))
metric_cols[1].metric("Avg CSAT", "4.55 / 5", "+0.07")
metric_cols[2].metric("Avg First Response", "38m", "-6m")
metric_cols[3].metric("Open P0s", open_p0s)

left, right = st.columns(2)
with left:
    volume_fig = px.line(
        ticket_volume_data(),
        x="Date",
        y="Tickets",
        markers=True,
        template="plotly_dark",
        title="Ticket volume, last 30 days",
    )
    volume_fig.update_traces(line_color="#06b6d4")
    volume_fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(volume_fig, use_container_width=True)

with right:
    csat_fig = px.bar(
        weekly_csat_data(),
        x="Week",
        y="CSAT",
        range_y=[4.0, 5.0],
        text_auto=".2f",
        template="plotly_dark",
        title="Weekly CSAT",
    )
    csat_fig.update_traces(marker_color="#7c3aed")
    csat_fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(csat_fig, use_container_width=True)

st.subheader("Engineer Workload")
workload_df = workload_data()
workload_fig = px.bar(
    workload_df,
    x="Engineer",
    y="Utilization",
    color="Risk",
    text="Utilization",
    color_discrete_map={"Healthy": "#22c55e", "Burnout risk": "#ef4444"},
    template="plotly_dark",
    title="Capacity utilization by engineer",
)
workload_fig.update_layout(
    yaxis_ticksuffix="%",
    yaxis_range=[0, 110],
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
)
st.plotly_chart(workload_fig, use_container_width=True)

risk_engineers = workload_df[workload_df["Risk"] == "Burnout risk"]
st.subheader("Team Health")
if risk_engineers.empty:
    st.markdown(
        "<span class='ok-pill'>No engineer is above 90% capacity.</span>",
        unsafe_allow_html=True,
    )
else:
    for _, engineer in risk_engineers.iterrows():
        st.markdown(
            f"<span class='risk-pill'>{engineer['Engineer']} is at {engineer['Utilization']}% capacity</span>",
            unsafe_allow_html=True,
        )

st.subheader("Weekly Digest")
category_counts = (
    pd.DataFrame(tickets)
    .groupby("category", as_index=False)
    .size()
    .rename(columns={"category": "Issue", "size": "Count"})
    .sort_values("Count", ascending=False)
    .head(3)
)

digest_cols = st.columns(3)
with digest_cols[0]:
    issue_items = "".join(
        f"<li><strong>{row['Issue']}</strong>: {int(row['Count'])} tickets</li>"
        for _, row in category_counts.iterrows()
    )
    st.markdown(
        f"""
        <div class="support-card">
            <div class="support-eyebrow">Top 3 issues this week</div>
            <ul>{issue_items}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with digest_cols[1]:
    st.markdown(
        f"""
        <div class="support-card">
            <div class="support-eyebrow">Runbooks generated</div>
            <h2>{len(st.session_state.runbooks)}</h2>
            <span class="muted-copy">Saved in the current session library</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

with digest_cols[2]:
    st.markdown(
        f"""
        <div class="support-card">
            <div class="support-eyebrow">Knowledge gaps</div>
            <h2>{len(st.session_state.knowledge_gaps)}</h2>
            <span class="muted-copy">Low-confidence KB questions logged</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
