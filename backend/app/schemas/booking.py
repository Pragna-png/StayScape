from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime


# CREATE BOOKING
class BookingCreate(BaseModel):
    room_id: int = Field(..., gt=0)
    check_in: date
    check_out: date
    guests: int = Field(..., gt=0)

# BOOKING RESPONSE
class BookingResponse(BaseModel):
    id: int
    user_id: int
    room_id: int
    check_in: date
    check_out: date
    guests: int
    total_price: int
    status: str
    created_at: datetime

    # Cancellation and refund details
    cancelled_at: datetime | None = None
    cancellation_reason: str | None = None
    refund_eligible: bool = False

    model_config = ConfigDict(from_attributes=True)
    # BOOKING UPDATE
class BookingUpdate(BaseModel):
    check_in: date
    check_out: date
    guests: int = Field(..., gt=0)
