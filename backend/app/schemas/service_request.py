from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ServiceRequestCreate(BaseModel):
    booking_id: int
    service_name: str
    request_details: Optional[str] = None


class ServiceRequestResponse(BaseModel):
    id: int
    user_id: int
    booking_id: int
    service_name: str
    request_details: Optional[str]
    status: str
    requested_at: datetime

    class Config:
        from_attributes = True
        
class ServiceRequestStatusUpdate(BaseModel):
    status: str        