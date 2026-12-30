from pydantic import BaseModel, ConfigDict
from datetime import datetime


class BookingActivityResponse(BaseModel):
    id: int
    booking_id: int
    user_id: int
    action: str
    details: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)