
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class ExperienceCreate(BaseModel):
    resort_id: int = Field(..., gt=0)
    name: str = Field(..., min_length=3, max_length=100)
    category: str = Field(..., min_length=3, max_length=50)
    description: str = Field(..., min_length=10)
    price: int = Field(default=0, ge=0)
    duration: str | None = None


class ExperienceUpdate(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    category: str = Field(..., min_length=3, max_length=50)
    description: str = Field(..., min_length=10)
    price: int = Field(..., ge=0)
    duration: str | None = None
    is_available: bool = True


class ExperienceResponse(BaseModel):
    id: int
    resort_id: int
    name: str
    category: str
    description: str
    price: int
    duration: str | None
    is_available: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
