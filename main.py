import os
import requests

from requests.auth import HTTPBasicAuth
from fastapi import FastAPI
from dotenv import load_dotenv
from fastapi.responses import RedirectResponse
from app.routes import router
from fastapi.middleware.cors import CORSMiddleware
from database import engine, SessionLocal
from app.models import Base, MaintenanceRecord

from fastapi.templating import Jinja2Templates
from fastapi.requests import Request

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

app.include_router(router)


@app.get("/")
def root():
    return {
        "status": "ok"
    }


@app.get("/dashboard")
def dashboard(request: Request):

    db = SessionLocal()

    try:

        records = db.query(MaintenanceRecord).all()

        total_issues = len(records)

        urgent_issues = len(
            [r for r in records if r.severity.lower() == "urgent"]
        )

        jira_created = len(
            [r for r in records if r.jira_ticket_id]
        )

        unique_machines = len(
            set(r.machine_id for r in records)
        )

        pending_issues = len(
            [r for r in records if r.status == "Pending"]
        )

        resolved_issues = len(
            [r for r in records if r.status == "Resolved"]
        )

        resolution_rate = round(
            (resolved_issues / total_issues) * 100,
            2
        ) if total_issues > 0 else 0

        return templates.TemplateResponse(
            request=request,
            name="dashboard.html",
            context={
                "records": records,
                "total_issues": total_issues,
                "urgent_issues": urgent_issues,
                "jira_created": jira_created,
                "unique_machines": unique_machines,
                "pending_issues": pending_issues,
                "resolved_issues": resolved_issues,
                "resolution_rate": resolution_rate
            }
        )

    finally:
        db.close()


@app.get("/resolve/{record_id}")
def resolve_ticket(record_id: int):

    db = SessionLocal()

    try:

        record = db.query(MaintenanceRecord).filter(
            MaintenanceRecord.id == record_id
        ).first()

        if record:

            record.status = "Resolved"

            db.commit()

            if record.jira_ticket_id:

                url = (
                    f"{os.getenv('JIRA_BASE_URL')}"
                    f"/rest/api/3/issue/{record.jira_ticket_id}/transitions"
                )

                payload = {
                    "transition": {
                        "id": "51"
                    }
                }

                response = requests.post(
                    url,
                    json=payload,
                    headers={
                        "Accept": "application/json",
                        "Content-Type": "application/json"
                    },
                    auth=HTTPBasicAuth(
                        os.getenv("JIRA_EMAIL"),
                        os.getenv("JIRA_API_TOKEN")
                    )
                )

                print(
                    "Jira Transition Status:",
                    response.status_code
                )

        return RedirectResponse(
            url="/dashboard",
            status_code=303
        )

    finally:
        db.close()