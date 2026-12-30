from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy import DateTime

from app.database import Base


class ResortImage(Base):
    __tablename__ = "resort_images"

    id = Column(Integer, primary_key=True, index=True)

    resort_id = Column(
        Integer,
        ForeignKey("resorts.id"),
        nullable=False
    )

    image_url = Column(String(500), nullable=False)

    caption = Column(String(200), nullable=True)

    is_primary = Column(Boolean, default=False, nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )