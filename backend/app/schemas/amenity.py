from pydantic import BaseModel
from typing import Optional


class AmenityCreate(BaseModel):
    resort_id: int
    name: str
    description: Optional[str] = None
    is_available: bool = True


class AmenityResponse(BaseModel):
    id: int
    resort_id: int
    name: str
    description: Optional[str] = None
    is_available: bool
    is_active: bool

    class Config:
        from_attributes = True