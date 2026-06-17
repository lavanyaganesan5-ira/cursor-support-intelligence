# Cursor Support Intelligence Platform

A multi-page Streamlit demo for support engineering managers at Cursor. The app combines live community signal, smart ticket routing, AI-generated runbooks, a support KB bot, and manager-level operating dashboards.

## Features

- **Live Ticket Intelligence**: fetches the latest Cursor forum posts from `https://forum.cursor.com/latest.json`, derives sentiment from title keywords, highlights trending issues, and charts issue categories.
- **Smart Routing Engine**: routes realistic Cursor support tickets by priority, wait time, skill match, and engineer capacity.
- **Runbook Generator**: uses Anthropic Claude Sonnet 4.6 to convert resolved tickets into structured runbooks.
- **KB Bot**: answers support engineer questions from Cursor product knowledge and logs low-confidence questions as knowledge gaps.
- **Manager Dashboard**: shows KPIs, mock ticket volume and CSAT trends, engineer workload, burnout risk, and weekly digest metrics.

## Setup

```bash
pip install -r requirements.txt
```

Set your Anthropic API key before using the Runbook Generator or KB Bot:

```bash
export ANTHROPIC_API_KEY="your-api-key"
```

Optionally override the model name:

```bash
export ANTHROPIC_MODEL="claude-sonnet-4-6"
```

## Run

```bash
streamlit run app.py
```

The app uses Streamlit's sidebar navigation with five demo pages:

1. Live Ticket Intelligence
2. Smart Routing Engine
3. Runbook Generator
4. KB Bot
5. Manager Dashboard

## Project Structure

```text
app.py
pages/
  01_ticket_intelligence.py
  02_smart_router.py
  03_runbook_generator.py
  04_kb_bot.py
  05_manager_dashboard.py
data/
  tickets.py
  engineers.py
  kb_content.py
utils/
  router.py
  anthropic_client.py
requirements.txt
README.md
```