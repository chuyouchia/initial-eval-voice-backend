"""FastAPI application for voice email backend."""
import os
from fastapi import FastAPI, Depends, HTTPException, status, Security, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv

from database import get_db
from models import User
from schemas import UserCreate, UserResponse

load_dotenv()

# NOTE: Database tables are now managed by Alembic migrations
# Run `alembic upgrade head` to create/update tables
# Previously: Base.metadata.create_all(bind=engine)  # Disabled in favor of Alembic

# API Key Security
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY environment variable is not set")

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)

def verify_api_key(api_key: str = Security(api_key_header)):
    """Verify the API key from request header."""
    if api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key"
        )
    return api_key

app = FastAPI(
    title="Voice Email Backend",
    description="API for storing user information from email",
    version="1.0.0",
    root_path="/api"
)

# Configure CORS
origins = [
    "http://localhost:3000",
    "https://voice.evergrovelabs.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {"message": "Voice Email Backend API is running", "status": "healthy"}


@app.post(
    "/users",
    response_model=UserResponse,
    dependencies=[Depends(verify_api_key)]
)
async def create_or_update_user(
    user: UserCreate,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Create a new user or update an existing user (upsert based on room_id).

    Requires X-API-Key header for authentication.

    Args:
        user: User data containing room_id and at least one of: user_name, phone_number, or user_email
        db: Database session

    Returns:
        Created or updated user with timestamps

    Raises:
        HTTPException: 400 if validation fails
        HTTPException: 403 if API key is invalid
        HTTPException: 500 if database error occurs
    """
    try:
        # Check if user already exists
        db_user = db.query(User).filter(User.room_id == user.room_id).first()

        if db_user:
            # Update existing user - only update fields that are provided
            if user.user_name is not None:
                db_user.user_name = user.user_name
            if user.phone_number is not None:
                db_user.phone_number = user.phone_number
            if user.user_email is not None:
                db_user.user_email = user.user_email

            db.commit()
            db.refresh(db_user)

            # Return 200 OK for updates
            response.status_code = status.HTTP_200_OK
            return db_user
        else:
            # Create new user
            db_user = User(
                room_id=user.room_id,
                user_name=user.user_name,
                phone_number=user.phone_number,
                user_email=user.user_email
            )

            db.add(db_user)
            db.commit()
            db.refresh(db_user)

            # Return 201 Created for new resources
            response.status_code = status.HTTP_201_CREATED
            return db_user

    except IntegrityError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Database integrity error: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while creating/updating the user: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint (no authentication required)."""
    return {"status": "healthy"}

