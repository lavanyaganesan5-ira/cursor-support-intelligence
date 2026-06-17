from __future__ import annotations

import html

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


FORUM_URL = "https://forum.cursor.com/latest.json"
CATEGORIES_URL = "https://forum.cursor.com/site.json"
REQUEST_HEADERS = {"User-Agent": "Cursor-Support-Intelligence-Demo/1.0"}

NEGATIVE_KEYWORDS = {
    "bug",
    "broken",
    "cannot",
    "can't",
    "crash",
    "error",
    "failed",
    "failure",
    "hang",
    "infinite",
    "issue",
    "lag",
    "loop",
    "missing",
    "slow",
    "stuck",
    "unpaid",
}
POSITIVE_KEYWORDS = {"thanks", "fixed", "resolved", "great", "love", "working"}


def derive_sentiment(title: str) -> str:
    normalized = title.lower()
    if any(keyword in normalized for keyword in NEGATIVE_KEYWORDS):
        return "🔴 Negative"
    if any(keyword in normalized for keyword in POSITIVE_KEYWORDS):
        return "🟢 Positive"
    return "🟡 Neutral"


@st.cache_data(ttl=300)
def fetch_forum_categories() -> dict[int, str]:
    response = requests.get(
        CATEGORIES_URL,
        timeout=12,
        headers=REQUEST_HEADERS,
    )
    response.raise_for_status()
    payload = response.json()
    category_payload = payload.get("categories", [])
    return {category["id"]: category["name"] for category in category_payload}


@st.cache_data(ttl=300)
def fetch_latest_topics() -> pd.DataFrame:
    response = requests.get(
        FORUM_URL,
        timeout=12,
        headers=REQUEST_HEADERS,
    )
    response.raise_for_status()
    payload = response.json()

    category_payload = payload.get("category_list", {}).get("categories") or payload.get("categories", [])
    categories = {category["id"]: category["name"] for category in category_payload}
    if not categories:
        try:
            categories = fetch_forum_categories()
        except requests.RequestException:
            categories = {}
    topics = payload.get("topic_list", {}).get("topics", [])

    rows = []
    for topic in topics[:20]:
        reply_count = topic.get("reply_count")
        if reply_count is None:
            reply_count = max(int(topic.get("posts_count", 1) or 1) - 1, 0)
        views = int(topic.get("views", 0) or 0)
        rows.append(
            {
                "Title": topic.get("title", "Untitled topic"),
                "Category": categories.get(
                    topic.get("category_id"),
                    f"Category {topic.get('category_id', 'Unknown')}",
                ),
                "Reply Count": int(reply_count),
                "Views": views,
                "Sentiment": derive_sentiment(topic.get("title", "")),
                "Created": topic.get("created_at"),
                "Latest Activity": topic.get("last_posted_at") or topic.get("bumped_at") or topic.get("created_at"),
                "Activity Score": views + int(reply_count) * 25,
            }
        )

    frame = pd.DataFrame(rows)
    if not frame.empty:
        frame["Created"] = pd.to_datetime(frame["Created"], errors="coerce", utc=True)
        frame["Latest Activity"] = pd.to_datetime(frame["Latest Activity"], errors="coerce", utc=True)
    return frame


st.title("📡 Live Ticket Intelligence")
st.caption("Live signal from Cursor community discussions, summarized for support operations.")

controls = st.columns([1, 4])
with controls[0]:
    if st.button("Auto-refresh", type="primary"):
        st.cache_data.clear()
        st.rerun()
with controls[1]:
    st.markdown(
        "<span class='muted-copy'>Source: forum.cursor.com/latest.json. Cached for 5 minutes unless refreshed.</span>",
        unsafe_allow_html=True,
    )

try:
    topics_df = fetch_latest_topics()
except requests.RequestException as exc:
    st.error(f"Could not fetch live forum data: {exc}")
    topics_df = pd.DataFrame()

if topics_df.empty:
    st.info("No live topics are available right now.")
else:
    total_views = int(topics_df["Views"].sum())
    total_replies = int(topics_df["Reply Count"].sum())
    negative_count = int(topics_df["Sentiment"].str.contains("Negative").sum())

    metric_cols = st.columns(3)
    metric_cols[0].metric("Topics scanned", len(topics_df))
    metric_cols[1].metric("Total views", f"{total_views:,}")
    metric_cols[2].metric("Negative sentiment", negative_count)

    st.subheader("Top 20 Latest Posts")
    st.dataframe(
        topics_df[["Title", "Category", "Reply Count", "Views", "Sentiment"]],
        hide_index=True,
        use_container_width=True,
    )

    st.subheader("Trending Issues This Week")
    cutoff = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=7)
    weekly_topics = topics_df[topics_df["Latest Activity"].ge(cutoff)]
    trending_source = weekly_topics if not weekly_topics.empty else topics_df
    trending = trending_source.sort_values("Activity Score", ascending=False).head(5)

    for _, topic in trending.iterrows():
        category = html.escape(str(topic["Category"]))
        sentiment = html.escape(str(topic["Sentiment"]))
        title = html.escape(str(topic["Title"]))
        st.markdown(
            f"""
            <div class="support-card">
                <div class="support-eyebrow">{category} · {sentiment}</div>
                <strong>{title}</strong><br />
                <span class="muted-copy">{int(topic['Views']):,} views · {int(topic['Reply Count'])} replies</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("Issues by Category")
    category_counts = (
        topics_df.groupby("Category", as_index=False)
        .size()
        .rename(columns={"size": "Issues"})
        .sort_values("Issues", ascending=False)
    )
    fig = px.bar(
        category_counts,
        x="Category",
        y="Issues",
        color="Issues",
        color_continuous_scale="Purples",
        template="plotly_dark",
        title="Latest forum topics by category",
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
