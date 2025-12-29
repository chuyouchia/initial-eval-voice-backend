"""Pydantic schemas for request and response validation."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, model_validator


class UserCreate(BaseModel):
    """Schema for creating or updating a user."""
    room_id: str = Field(..., min_length=1, description="Room identifier")
    user_name: Optional[str] = Field(None, description="User's name")
    phone_number: Optional[str] = Field(None, description="User's phone number")
    user_email: Optional[EmailStr] = Field(None, description="User's email address")

    @model_validator(mode='after')
    def check_at_least_one_field(self):
        """Ensure at least one of user_name, phone_number, or user_email is provided."""
        if not any([self.user_name, self.phone_number, self.user_email]):
            raise ValueError(
                "At least one of user_name, phone_number, or user_email must be provided"
            )
        return self


class UserResponse(BaseModel):
    """Schema for user response."""
    room_id: str
    user_name: Optional[str]
    phone_number: Optional[str]
    user_email: Optional[EmailStr]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

