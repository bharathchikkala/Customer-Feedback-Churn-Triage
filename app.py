import os
import pandas as pd
import mysql.connector
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

class SQLQueryOutput(BaseModel):
    sql_query: str = Field(description="A valid, read-only MySQL SELECT query. Do not include markdown or backticks.")
    explanation: str = Field(description="One short sentence explaining what this SQL query retrieves.")

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

def load_all_tickets():
    conn = get_db_connection()
    df = pd.read_sql("SELECT * FROM analyzed_tickets", conn)
    conn.close()
    return df


def generate_sql_from_question(user_question: str):
    table_schema = """
    Table name: analyzed_tickets
    Columns:
    - ticket_id (INT)
    - customer_name (VARCHAR)
    - ticket_date (DATE)
    - raw_text (TEXT)
    - sentiment (VARCHAR: 'Positive', 'Negative', 'Neutral')
    - issue_category (VARCHAR: 'Delivery', 'Payment', 'Product Quality', 'App Bug', 'None')
    - urgency_score (INT: 1 to 5, where 5 is most critical)
    - churn_risk (BOOLEAN: 1 for True, 0 for False)
    - short_summary (VARCHAR)
    """

    prompt = f"""
    You are a senior MySQL data analyst. Convert the user's question into a safe, read-only MySQL SELECT query using ONLY the schema below.

    Rules:
    - ALWAYS include a WHERE clause when the user filters by satisfaction, complaints, categories, urgency, or churn.
    - Map words like "satisfied", "happy", "loved", or "good" to sentiment = 'Positive'.
    - Map words like "angry", "unhappy", "bad", or "complaints" to sentiment = 'Negative'.
    - Map "churn" or "leaving" to churn_risk = 1.
    - Never use DROP, DELETE, UPDATE, or INSERT.

    {table_schema}

    User Question: {user_question}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": SQLQueryOutput,
        },
    )
    return response.parsed

st.set_page_config(page_title="Customer Churn & Triage Intelligence", layout="wide")
st.title("Customer Feedback & Churn Triage Intelligence")
st.markdown("Automated LLM ETL Pipeline + Natural Language to SQL Analytics")

df = load_all_tickets()

col1, col2, col3 = st.columns(3)
col1.metric("Total Analyzed Tickets", len(df))
col2.metric("High Urgency (Score >= 4)", len(df[df["urgency_score"] >= 4]))
col3.metric("Churn Risk Flagged", int(df["churn_risk"].sum()))

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Complaints by Issue Category")
    cat_counts = df[df["issue_category"] != "None"]["issue_category"].value_counts()
    st.bar_chart(cat_counts)

with chart_col2:
    st.subheader("Tickets by Urgency Level (1-5)")
    urgency_counts = df["urgency_score"].value_counts().sort_index()
    st.bar_chart(urgency_counts)

st.divider()
st.subheader("Ask Your Database in Plain English (Text-to-SQL)")
st.caption("Try asking: 'Show all Payment tickets with urgency score 5' or 'Count churn risk tickets by issue category'")

user_question = st.text_input("Enter your business question:")

if st.button("Run AI Query") and user_question:
    try:
        ai_sql = generate_sql_from_question(user_question)
        query = ai_sql.sql_query.strip()

        if not query.upper().startswith("SELECT"):
            st.error("Security Guardrail: Only SELECT queries are permitted.")
        else:
            st.info(f"**AI Logic:** {ai_sql.explanation}")
            st.code(query, language="sql")

            conn = get_db_connection()
            result_df = pd.read_sql(query, conn)
            conn.close()

            st.dataframe(result_df, use_container_width=True)

    except Exception as e:
        st.error(f"Query Error: {e}")

with st.expander("View Full Structured MySQL Table"):
    st.dataframe(df, use_container_width=True)