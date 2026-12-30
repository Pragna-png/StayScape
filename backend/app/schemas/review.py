from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


# CREATE REVIEW

class ReviewCreate(BaseModel):
    resort_id: int = Field(..., gt=0)
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(..., min_length=5, max_length=1000)


# UPDATE REVIEW

class ReviewUpdate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(..., min_length=5, max_length=1000)


# REVIEW RESPONSE

class ReviewResponse(BaseModel):
    id: int
    user_id: int
    resort_id: int
    rating: int
    comment: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
