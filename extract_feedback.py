import os
import json
from dotenv import load_dotenv
from google import genai
from typing import Literal
from pydantic import BaseModel, Field

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class FeedbackAnalysis(BaseModel):
    sentiment: Literal["Positive", "Negative", "Neutral"]
    issue_category: Literal["Delivery", "Payment", "Product Quality", "App Bug", "None"]
    urgency_score: int = Field(description="Priority from 1 (low) to 5 (critical/account locked)")
    churn_risk: bool = Field(description="True if customer threatens to cancel, switch, or demands refund")
    short_summary: str = Field(description="A crisp 5-to-8 word summary of the core issue")


sample_tickets = [
    "Money got deducted twice from my UPI account and support is not replying! Closing my account tomorrow if not fixed.",
    "The delivery guy was super polite and the package arrived a day early. Great service!",
    "App keeps crashing every time I try to apply a coupon code at checkout."
]

for index, ticket in enumerate(sample_tickets, start=1):
    prompt = f"Analyze this customer feedback and extract structured business insights:\n\n{ticket}"

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": FeedbackAnalysis,
        },
    )

    clean_data = json.loads(response.text)
    print(f"--- Ticket {index} ---")
    print(json.dumps(clean_data, indent=2))