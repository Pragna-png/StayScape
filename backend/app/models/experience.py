from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy import DateTime

from app.database import Base


class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True, index=True)

    resort_id = Column(
        Integer,
        ForeignKey("resorts.id"),
        nullable=False
    )

    name = Column(String(100), nullable=False)

    category = Column(String(50), nullable=False)

    description = Column(Text, nullable=False)

    price = Column(Integer, nullable=False, default=0)

    duration = Column(String(50), nullable=True)

    is_available = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
