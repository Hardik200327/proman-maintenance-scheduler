from sqlalchemy import Column, Integer, String, DateTime
from database import Base
from sqlalchemy import DateTime
from datetime import datetime




class MaintenanceRecord(Base):

    __tablename__ = "maintenance_records"

    id = Column(Integer, primary_key=True, index=True)

    machine_id = Column(String(100))

    issue_type = Column(String(100))

    severity = Column(String(50))

    operator_name = Column(String(100))

    description = Column(String(500))
    timestamp = Column(DateTime, default=datetime.utcnow)

    status = Column(String(50), default="Pending")

    jira_ticket_id = Column(String(100), nullable=True)

    calendar_link = Column(String(500), nullable=True)