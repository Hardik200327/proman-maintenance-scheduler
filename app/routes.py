from fastapi import APIRouter

from app.schemas import MachineMaintenanceRequest

from worker_tasks.tasks import process_anomaly

from database import SessionLocal

from app.models import MaintenanceRecord

router = APIRouter()
@router.post("/report-anomaly")
async def report_anomaly(
    report: MachineMaintenanceRequest
):

    db = SessionLocal()

    try:

        new_record = MaintenanceRecord(

            machine_id=report.machine_id,
            issue_type=report.issue_type,
            severity=report.severity,
            operator_name=report.operator_name,
            description=report.description,
            timestamp=report.timestamp
        )

        db.add(new_record)

        db.commit()

        db.refresh(new_record)

        process_anomaly(
            report.model_dump(),
            new_record.id
        )

        return {
            "message": "Anomaly processed successfully",
            "record_id": new_record.id
        }

    finally:
        db.close()