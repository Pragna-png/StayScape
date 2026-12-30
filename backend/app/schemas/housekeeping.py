from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class HousekeepingTaskCreate(BaseModel):
    room_id: int
    assigned_to: Optional[int] = None
    task_type: str
    description: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class HousekeepingTaskResponse(BaseModel):
    id: int
    room_id: int
    assigned_to: Optional[int]
    task_type: str
    description: Optional[str]
    status: str
    scheduled_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class HousekeepingStatusUpdate(BaseModel):
    status: str