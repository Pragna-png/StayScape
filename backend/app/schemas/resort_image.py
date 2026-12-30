from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class ResortImageCreate(BaseModel):
    resort_id: int = Field(..., gt=0)
    image_url: str = Field(..., min_length=5, max_length=500)
    caption: str | None = Field(default=None, max_length=200)
    is_primary: bool = False
class ResortImageUpdate(BaseModel):
    image_url: str = Field(..., min_length=5, max_length=500)
    caption: str | None = Field(default=None, max_length=200)
    is_primary: bool = False

class ResortImageResponse(BaseModel):
    id: int
    resort_id: int
    image_url: str
    caption: str | None
    is_primary: bool
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)