from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class RoomCreate(BaseModel):
    resort_id: int = Field(..., gt=0)
    room_number: str = Field(..., min_length=1, max_length=20)
    room_type: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None
    capacity: int = Field(..., gt=0)
    price_per_night: int = Field(..., gt=0)


class RoomResponse(BaseModel):
    id: int
    resort_id: int
    room_number: str
    room_type: str
    description: Optional[str]
    capacity: int
    price_per_night: int
    is_available: bool
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class RoomUpdate(BaseModel):
    room_number: Optional[str] = Field(None, min_length=1, max_length=20)
    room_type: Optional[str] = Field(None, min_length=2, max_length=50)
    description: Optional[str] = None
    capacity: Optional[int] = Field(None, gt=0)
    price_per_night: Optional[int] = Field(None, gt=0)
    is_available: Optional[bool] = None