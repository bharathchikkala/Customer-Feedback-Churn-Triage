# Automated Customer Feedback & Churn Triage Engine

An end-to-end GenAI Data Engineering pipeline that transforms unstructured customer support tickets into structured relational data in **MySQL**, paired with a **Natural Language to SQL (Text-to-SQL)** analytics web application built with **Streamlit**.

---

## Business Problem
Customer support teams receive thousands of unstructured tickets daily. Traditional keyword or Regex rules fail to capture customer intent, urgency, or churn risk—causing critical payment failures and account cancellation threats to get buried under routine feedback.

This pipeline automates unstructured-to-SQL data enrichment and enables non-technical stakeholders to query support metrics using plain English.

---

## System Architecture

```text
[Raw Support Tickets (CSV)]
         │
         ▼  (Python Batch Ingestion + Exponential Backoff Retry)
[Google Gemini API + Pydantic Schema Enforcement]
         │
         ▼  (Strict JSON: Sentiment, Category, Urgency, Churn Risk)
[MySQL Relational Database (Idempotent Upsert)]
         │
         ▼  (Live KPI Metrics + Read-Only Text-to-SQL Guardrails)
[Streamlit Interactive Analytics App]
```

---

## Key Technical Features
- **Structured Output Enforcement:** Uses **Pydantic (`BaseModel` & `Literal`)** with the Google Gemini API to guarantee strict schema compliance and prevent malformed text from breaking database ingestion.
- **Fault-Tolerant & Idempotent ETL:** Implements retry logic with exponential backoff for API resilience (`503`/`429` handling) and MySQL `ON DUPLICATE KEY UPDATE` parameterized queries to prevent SQL injection and duplicate records.
- **Safe Text-to-SQL Interface:** Injects DDL table schemas into prompts to generate accurate MySQL `SELECT` queries from plain English, protected by read-only validation guardrails.

---

## Tech Stack
- **Language:** Python 3.14
- **LLM & Validation:** Google Gemini API (`google-genai`), Pydantic
- **Data Processing & Database:** Pandas, MySQL, `mysql-connector-python`
- **Frontend & Visualization:** Streamlit
- **Security & Configuration:** `python-dotenv`

---

## Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com
   cd customer-feedback-pipeline
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=customer_triage_db
   ```

4. **Initialize MySQL database**
   Run `schema.sql` in MySQL Workbench to create `customer_triage_db` and `analyzed_tickets`.

5. **Run the ETL pipeline & launch the app**
   ```bash
   python etl_pipeline.py
   streamlit run app.py
   ```
   
## Application Preview

### Executive KPI & Issue Category Overview
![Dashboard Overview](assets/dashboard_overview.png)

### Natural Language to SQL Query Engine
![Text-to-SQL Demo](assets/text_to_sql_demo.png)