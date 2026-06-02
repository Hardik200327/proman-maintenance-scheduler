from pydantic import BaseModel
from datetime import datetime

class MachineMaintenanceRequest(BaseModel):

    machine_id: str
    issue_type: str
    severity: str
    operator_name: str
    description: str
    timestamp: datetime