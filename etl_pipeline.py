import os
import json
import time
from typing import Literal
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

class FeedbackAnalysis(BaseModel):
    sentiment: Literal["Positive", "Negative", "Neutral"]
    issue_category: Literal["Delivery", "Payment", "Product Quality", "App Bug", "None"]
    urgency_score: int = Field(description="Priority from 1 (low) to 5 (critical/account locked)")
    churn_risk: bool = Field(description="True if customer threatens to cancel, switch, or demands refund")
    short_summary: str = Field(description="A crisp 5-to-8 word summary of the core issue")

def connect_to_mysql():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


def analyze_ticket(raw_text: str, max_retries: int = 3) -> dict:
    prompt = f"Analyze this customer feedback and extract structured business insights:\n\n{raw_text}"

    for attempt in range(1, max_retries + 1):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": FeedbackAnalysis,
                },
            )
            return json.loads(response.text)

        except Exception as e:
            if attempt < max_retries:
                wait_time = attempt * 5  # Waits 5s on 1st fail, 10s on 2nd fail
                print(f"  Server busy (Attempt {attempt}/{max_retries}). Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise e  # If it fails all 3 times, send the error to run_pipeline()

def run_pipeline():
    df = pd.read_csv("raw_tickets.csv")
    conn = connect_to_mysql()
    cursor = conn.cursor()

    insert_query = """
        INSERT INTO analyzed_tickets 
        (ticket_id, customer_name, ticket_date, raw_text, sentiment, issue_category, urgency_score, churn_risk, short_summary)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        sentiment = VALUES(sentiment),
        issue_category = VALUES(issue_category),
        urgency_score = VALUES(urgency_score),
        churn_risk = VALUES(churn_risk),
        short_summary = VALUES(short_summary)
    """

    for _, row in df.iterrows():
        try:
            print(f"Processing Ticket #{row['ticket_id']}...")
            ai_result = analyze_ticket(row["raw_text"])

            record = (
                int(row["ticket_id"]),
                str(row["customer_name"]),
                str(row["ticket_date"]),
                str(row["raw_text"]),
                ai_result["sentiment"],
                ai_result["issue_category"],
                int(ai_result["urgency_score"]),
                bool(ai_result["churn_risk"]),
                ai_result["short_summary"]
            )

            cursor.execute(insert_query, record)
            conn.commit()
            time.sleep(2)

        except Exception as e:
            print(f"Error on Ticket #{row['ticket_id']}: {e}")

    cursor.close()
    conn.close()
    print("ETL Pipeline Complete! All tickets saved to MySQL.")

if __name__ == "__main__":
    run_pipeline()