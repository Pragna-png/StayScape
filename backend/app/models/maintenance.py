from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class MaintenanceRequest(Base):
    __tablename__ = "maintenance_requests"

    id = Column(Integer, primary_key=True, index=True)

    room_id = Column(
        Integer,
        ForeignKey("rooms.id"),
        nullable=True
    )

    resort_id = Column(
        Integer,
        ForeignKey("resorts.id"),
        nullable=False
    )

    reported_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    assigned_to = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    issue_title = Column(String(150), nullable=False)

    description = Column(Text, nullable=True)

    priority = Column(String(20), default="medium", nullable=False)

    status = Column(String(20), default="pending", nullable=False)

    reported_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    resolved_at = Column(DateTime(timezone=True), nullable=True)

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )