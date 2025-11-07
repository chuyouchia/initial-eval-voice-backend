"""SQLAlchemy database models."""
from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
from database import Base


class User(Base):
    """User model with email as primary key."""
    __tablename__ = "users"

    user_email = Column(String, primary_key=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    room_id = Column(String, nullable=False)

    def __repr__(self):
        return f"<User(user_email='{self.user_email}', room_id='{self.room_id}', created_at='{self.created_at}')>"

