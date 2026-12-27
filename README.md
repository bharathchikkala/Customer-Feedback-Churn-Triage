# Customer Feedback & Churn Triage Pipeline

An end-to-end Python pipeline that turns unstructured customer support tickets into structured MySQL records using the Gemini API and Pydantic, paired with a Streamlit dashboard and a read-only Text-to-SQL search bar.

## Project Overview

Support tickets arrive as messy free text, making it hard to track urgent complaints or spot customers at risk of churning. This project automates ticket classification into a fixed schema, loads verified records into MySQL, and gives non-technical users a simple interface to filter KPIs and query the database in plain English.

## Pipeline Workflow

1. **Structured Extraction (`extract_feedback.py`)**
   - Reads **100 unstructured customer support tickets** from `raw_tickets.csv`.
   - Calls the **Gemini API** with **Pydantic** schema validation to extract **5 structured fields** into JSON: `sentiment`, `issue_category`, `urgency_score`, `churn_risk`, and `summary`.

2. **Database Loading (`etl_pipeline.py`, `sql/schema.sql`)**
   - Loads parsed records into MySQL using parameterized queries to prevent SQL injection and duplicate entries.
   - Uses retry logic to handle API timeouts cleanly.
   - Across the dataset, the pipeline flagged **33 high-urgency issues** and **25 churn-risk customers**.

3. **Interactive Dashboard & Text-to-SQL (`app.py`)**
   - Built a **Streamlit** app displaying live KPI metrics and ticket breakdowns directly from MySQL.
   - Added a plain-English **Text-to-SQL** search bar restricted to read-only `SELECT` queries so users can explore ticket data without writing SQL.

## Dashboard Preview

![Dashboard KPIs](assets/Dashboard_overview.png)
![Text-to-SQL Search 3](assets/text_to_sql_03.png)
![Text-to-SQL Search 1](assets/text_to_sql_01.png)
![Text-to-SQL Search 2](assets/text_to_sql_02.png)



## Tech Stack

- **Extraction & Validation:** Python, Gemini API, Pydantic, JSON
- **Database:** MySQL
- **App & Visualization:** Streamlit

## Repository Structure

- `extract_feedback.py` — Gemini API + Pydantic structured extraction script
- `etl_pipeline.py` — Batch processing, retry logic, and MySQL loader
- `app.py` — Streamlit KPI dashboard and read-only Text-to-SQL interface
- `api_check.py` — Quick Gemini API connection test
- `raw_tickets.csv` — Input dataset of 100 customer support tickets
- `sql/schema.sql` — MySQL database and table schema
- `.env.example` — Template for required API and MySQL environment variables
- `requirements.txt` — Python dependencies

## How to Run Locally

1. Clone the repository and install dependencies:
   ```bash
   pip install -r requirements.txt
