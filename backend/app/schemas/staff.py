from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class StaffCreate(BaseModel):
    full_name: str
    email: str
    phone_number: Optional[str] = None
    department: str
    position: str


class StaffResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone_number: Optional[str]
    department: str
    position: str
    is_active: bool
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class StaffUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None
    is_active: Optional[bool] = None