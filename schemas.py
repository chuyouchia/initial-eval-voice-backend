"""Pydantic schemas for request and response validation."""
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    user_email: EmailStr = Field(..., description="User's email address")
    room_id: str = Field(..., min_length=1, description="Room identifier")


class UserResponse(BaseModel):
    """Schema for user response."""
    user_email: EmailStr
    created_at: datetime
    room_id: str

    class Config:
        from_attributes = True

