from celery_app import celery

import os
import requests

from dotenv import load_dotenv
from requests.auth import HTTPBasicAuth

from database import SessionLocal
from app.models import MaintenanceRecord

from calendar_helper import create_maintenance_event
from email_helper import send_email

import os

print(os.getenv("SMTP_SERVER"))
print(os.getenv("SMTP_EMAIL"))

@celery.task
def process_anomaly(data, record_id):

    print("Processing anomaly...")

    url = f"{os.getenv('JIRA_BASE_URL')}/rest/api/3/issue"

    auth = HTTPBasicAuth(
        os.getenv("JIRA_EMAIL"),
        os.getenv("JIRA_API_TOKEN")
    )

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    payload = {
        "fields": {

            "project": {
                "key": os.getenv("JIRA_PROJECT_KEY")
            },

            "summary":
                f"Machine Issue - {data['machine_id']}",

            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text":
                                    f"""
Machine ID: {data['machine_id']}
Issue Type: {data['issue_type']}
Severity: {data['severity']}
Operator: {data['operator_name']}

Description:
{data['description']}
"""
                            }
                        ]
                    }
                ]
            },

            "issuetype": {
                "name": "Task"
            }
        }
    }

    response = requests.post(
        url,
        json=payload,
        headers=headers,
        auth=auth
    )

    print("STATUS:", response.status_code)
    print("RESPONSE:", response.text)

    if response.status_code == 201:

        jira_ticket_key = response.json()["key"]

        db = SessionLocal()

        try:

            record = db.query(MaintenanceRecord).filter(
                MaintenanceRecord.id == record_id
            ).first()

            if record:

                record.jira_ticket_id = jira_ticket_key

                db.commit()

                print("Database updated with Jira ticket ID")

            calendar_link = create_maintenance_event(
                machine_id=data["machine_id"],
                issue_type=data["issue_type"],
                severity=data["severity"],
                jira_ticket=jira_ticket_key,
                

            )
            db = SessionLocal()

            record = db.query(MaintenanceRecord).filter(
            MaintenanceRecord.id == record_id
            ).first()

            if record:
                  record.calendar_link = calendar_link
                  db.commit()
            db.close()
            send_email(
                    machine_id=data["machine_id"],
                    issue_type=data["issue_type"],
                    severity=data["severity"],
                    jira_ticket=jira_ticket_key,
                    calendar_link=calendar_link
)

            print("Calendar Link:", calendar_link)

            return "Jira ticket created"

        except Exception as e:

            print("Calendar Error:", str(e))

            return f"Calendar Error: {e}"

        finally:

            db.close()

    else:

        print("Failed to create Jira ticket")

        return "Failed"