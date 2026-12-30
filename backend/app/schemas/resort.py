from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class ResortCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=150)
    location: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = None
    price_per_night: int = Field(..., gt=0)
    rating: int = Field(default=0, ge=0, le=5)


class ResortResponse(BaseModel):
    id: int
    name: str
    location: str
    description: Optional[str]
    price_per_night: int
    rating: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
class ResortUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=150)
    location: Optional[str] = Field(None, min_length=2, max_length=200)
    description: Optional[str] = None
    price_per_night: Optional[int] = Field(None, gt=0)
    rating: Optional[int] = Field(None, ge=0, le=5)    