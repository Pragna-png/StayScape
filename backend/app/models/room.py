from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint
from app.database import Base



class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)

    resort_id = Column(
        Integer,
        ForeignKey("resorts.id"),
        nullable=False
    )

    room_number = Column(String(20), nullable=False)

    room_type = Column(String(50), nullable=False)

    description = Column(String(500), nullable=True)

    capacity = Column(Integer, nullable=False)

    price_per_night = Column(Integer, nullable=False)

    is_available = Column(Boolean, default=True)

    is_active = Column(Boolean, default=True)

    __table_args__ = (
        UniqueConstraint(
            "resort_id",
            "room_number",
            name="unique_room_number_per_resort"
        ),
    )