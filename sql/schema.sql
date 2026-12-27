CREATE DATABASE IF NOT EXISTS customer_triage_db;
USE customer_triage_db;

CREATE TABLE IF NOT EXISTS analyzed_tickets (
    ticket_id INT PRIMARY KEY,
    customer_name VARCHAR(100),
    ticket_date DATE,
    raw_text TEXT,
    sentiment VARCHAR(20),
    issue_category VARCHAR(50),
    urgency_score INT,
    churn_risk BOOLEAN,
    short_summary VARCHAR(255)
);