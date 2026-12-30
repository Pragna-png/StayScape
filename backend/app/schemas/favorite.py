from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class FavoriteCreate(BaseModel):
    resort_id: int = Field(..., gt=0)


class FavoriteResponse(BaseModel):
    id: int
    user_id: int
    resort_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)