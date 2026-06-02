import os
import smtplib

from email.mime.text import MIMEText
from dotenv import load_dotenv

from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(dotenv_path=env_path)


def send_email(
    machine_id,
    issue_type,
    severity,
    jira_ticket,
    calendar_link
):

    subject = f"Maintenance Alert - {jira_ticket}"

    body = f"""
Machine ID: {machine_id}

Issue Type: {issue_type}

Severity: {severity}

Jira Ticket: {jira_ticket}

Calendar Event:
{calendar_link}
"""

    msg = MIMEText(body)

    msg["Subject"] = subject
    msg["From"] = os.getenv("SMTP_EMAIL")
    msg["To"] = os.getenv("SMTP_EMAIL")

    try:

        server = smtplib.SMTP(
            os.getenv("SMTP_SERVER"),
            int(os.getenv("SMTP_PORT"))
        )

        server.starttls()

        server.login(
            os.getenv("SMTP_EMAIL"),
            os.getenv("SMTP_PASSWORD")
        )

        server.send_message(msg)

        server.quit()

        print("Email Sent Successfully")

    except Exception as e:

        print("Email Error:", str(e))