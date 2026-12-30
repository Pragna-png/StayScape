from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from app.database import Base

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    room_id = Column(
        Integer,
        ForeignKey("rooms.id"),
        nullable=False
    )

    check_in = Column(Date, nullable=False)

    check_out = Column(Date, nullable=False)

    guests = Column(Integer, nullable=False)

    total_price = Column(Integer, nullable=False)

    status = Column(
        String(20),
        default="pending",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    cancelled_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    cancellation_reason = Column(
        String(255),
        nullable=True
    )

    refund_eligible = Column(
        Boolean,
        default=False,
        nullable=False
    )   