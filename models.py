"""SQLAlchemy database models."""
from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
from database import Base


class User(Base):
    """User model with room_id as primary key."""
    __tablename__ = "users"

    room_id = Column(String, primary_key=True, index=True, nullable=False)
    user_name = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    user_email = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<User(room_id='{self.room_id}', user_name='{self.user_name}', phone_number='{self.phone_number}', user_email='{self.user_email}', created_at='{self.created_at}')>"

