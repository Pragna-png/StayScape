from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional


# User Registration Schema
class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=3, max_length=150)
    email: EmailStr
    phone_number: Optional[str] = Field(None, max_length=15)
    password: str = Field(..., min_length=8, max_length=72)


# User Response Schema
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone_number: Optional[str]
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)