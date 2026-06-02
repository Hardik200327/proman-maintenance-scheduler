from google.oauth2 import service_account
from googleapiclient.discovery import build

from datetime import datetime, timedelta

SCOPES = ['https://www.googleapis.com/auth/calendar']

SERVICE_ACCOUNT_FILE = 'service-account.json'

def get_slot_by_severity(severity):

    severity = severity.lower()

    if severity == "urgent":

        start_time = datetime.now() + timedelta(minutes=15)
        end_time = start_time + timedelta(hours=1)

    elif severity == "severe":

        start_time = datetime.now() + timedelta(hours=1)
        end_time = start_time + timedelta(minutes=45)

    elif severity == "medium":

        start_time = datetime.now() + timedelta(hours=4)
        end_time = start_time + timedelta(minutes=30)

    else:

        tomorrow = datetime.now() + timedelta(days=1)

        start_time = tomorrow.replace(
            hour=10,
            minute=0,
            second=0,
            microsecond=0
        )

        end_time = start_time + timedelta(minutes=30)

    return start_time, end_time
def create_maintenance_event(
    machine_id,
    issue_type,
    severity,
    jira_ticket
):

    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES
    )

    service = build(
        'calendar',
        'v3',
        credentials=credentials
    )

    start_time, end_time = get_slot_by_severity(severity)

    event = {
        'summary': f'Maintenance - Machine {machine_id}',

        'description':
            f"""
Machine: {machine_id}

Issue: {issue_type}

Severity: {severity}

Jira Ticket: {jira_ticket}
""",

        'start': {
            'dateTime': start_time.isoformat(),
            'timeZone': 'Asia/Kolkata'
        },

        'end': {
            'dateTime': end_time.isoformat(),
            'timeZone': 'Asia/Kolkata'
        }
    }

    created_event = service.events().insert(
        calendarId='c90e6f3cc6a1a903183daaecae257390b8fd178d75e26f4a634d304bafa80860@group.calendar.google.com',
        body=event
    ).execute()
    print("EVENT ID:", created_event.get("id"))
    print("CALENDAR:", created_event.get("organizer"))
    print("EVENT:", created_event)

    print(
        "Calendar Event Created:",
        created_event.get("htmlLink")
    )

    return created_event.get("htmlLink")
