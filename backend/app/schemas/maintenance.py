from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MaintenanceRequestCreate(BaseModel):
    room_id: Optional[int] = None
    resort_id: int
    issue_title: str
    description: Optional[str] = None
    priority: str = "medium"


class MaintenanceRequestResponse(BaseModel):
    id: int
    room_id: Optional[int]
    resort_id: int
    reported_by: int
    assigned_to: Optional[int]
    issue_title: str
    description: Optional[str]
    priority: str
    status: str
    reported_at: Optional[datetime]
    resolved_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class MaintenanceStatusUpdate(BaseModel):
    status: str

class MaintenanceAssignment(BaseModel):
    assigned_to: int    


