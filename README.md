# jobflow-monitor 

A self-monitoring Data Engineering pipeline that extracts, validates, and analyzes job market data from the Adzuna API — with automatic data quality checks, Telegram alerts, and a live analytics dashboard.

> Built as a portfolio project to demonstrate production-grade Data Engineering practices: observability, data quality enforcement, and automated orchestration.

---

## Architecture
```
Adzuna API
    │
    ▼
[Bronze Layer] ── Raw JSON stored as-is
    │
    ▼
[Silver Layer] ── Pydantic validation + Quality Gate (>10% errors → STOP + Telegram alert)
    │
    ▼
[Gold Layer]   ── DuckDB Data Warehouse + analytical views
    │
    ▼
[Dashboard]    ── Streamlit + Plotly
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Extraction | Python, Requests, Adzuna API |
| Validation | Pydantic v2 |
| Orchestration | Dagster |
| Storage | Parquet (Silver), DuckDB (Gold) |
| Alerting | Telegram Bot API |
| Dashboard | Streamlit, Plotly |

---

## Key Features

**Bronze → Silver → Gold architecture** — raw data is never overwritten. Each layer has a clear contract.

**Automatic data quality enforcement** — every record is validated against a Pydantic schema before reaching the Data Warehouse. Rules enforced: non-empty job title, non-negative salary, valid date (post-2010), salary_min ≤ salary_max.

**Quality Gate** — if more than 10% of records fail validation in a single run, the pipeline halts automatically and sends a Telegram alert:
```
⚠️ jobflow-monitor
Data quality degradation detected in Adzuna feed.
Process stopped to avoid contaminating the Data Warehouse.
- Total records: 50
- Failed records: 6
- Error rate: 12% (threshold: 10%)
```

**Dagster orchestration** — full observability UI at localhost:3000. Each op (extract, transform, load) has individual logs, run history, and retry capability. Scheduled daily at 08:00 Europe/Madrid.

**Telegram notifications** — success and failure alerts sent automatically to mobile on every pipeline run.

---

## Project Structure
```
jobflow-monitor/
├── pipeline/
│   ├── extract.py        # Adzuna API → Bronze JSON
│   ├── transform.py      # Pydantic validation → Silver Parquet
│   ├── load.py           # Silver Parquet → Gold DuckDB
│   └── alertas.py        # Telegram Bot integration
├── models/
│   └── job_offer.py      # Pydantic schema with validators
├── dagster_pipeline/
│   ├── jobs.py           # Ops, job definition, daily schedule
│   └── __init__.py       # Dagster Definitions
├── data/
│   ├── bronze/           # Raw JSON files
│   ├── silver/           # Validated Parquet files
│   └── gold/             # DuckDB warehouse
├── dashboard.py          # Streamlit analytics dashboard
├── Dockerfile            # Container-ready (portfolio)
└── .env                  # API keys (not committed)
```

---

## Setup

**1. Clone and create virtual environment**
```bash
git clone https://github.com/abderrahimhtml/jobflow-monitor
cd jobflow-monitor
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Configure environment variables**
```bash
cp .env.example .env
# Fill in your Adzuna and Telegram credentials
```

**4. Run the pipeline manually**
```bash
python -m pipeline.extract
python -m pipeline.transform
python -m pipeline.load
```

**5. Launch Dagster UI**
```bash
dagster dev -m dagster_pipeline
# Open http://localhost:3000
```

**6. Launch dashboard**
```bash
streamlit run dashboard.py
# Open http://localhost:8501
```

---

## Environment Variables
```
ADZUNA_APP_ID=your_app_id
ADZUNA_APP_KEY=your_app_key
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

---

## What I learned

- Designing a medallion architecture (Bronze/Silver/Gold) for a real API data source
- Enforcing data contracts with Pydantic v2 validators and model-level validation
- Building observable pipelines with Dagster ops, jobs, and schedules
- Integrating real-time alerting into a data pipeline with the Telegram Bot API
- Using DuckDB as a zero-cost local Data Warehouse with analytical SQL views

---

*Part of my Data Engineering portfolio — [github.com/abderrahimhtml](https://github.com/abderrahimhtml)*