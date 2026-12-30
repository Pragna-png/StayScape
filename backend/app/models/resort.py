from sqlalchemy import Column, Integer, String, Text, Boolean
from app.database import Base


class Resort(Base):
    __tablename__ = "resorts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    location = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    price_per_night = Column(Integer, nullable=False)
    rating = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)