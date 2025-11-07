"""FastAPI application for voice email backend."""
import os
from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv

from database import engine, get_db, Base
from models import User
from schemas import UserCreate, UserResponse

load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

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
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)]
)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user with email and room_id.
    
    Requires X-API-Key header for authentication.
    
    Args:
        user: User data containing email and room_id
        db: Database session
    
    Returns:
        Created user with timestamp
        
    Raises:
        HTTPException: 400 if email already exists
        HTTPException: 403 if API key is invalid
    """
    try:
        # Create new user instance
        db_user = User(
            user_email=user.user_email,
            room_id=user.room_id
        )
        
        # Add to database
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        return db_user
    
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email '{user.user_email}' already exists. Each email can only be registered once."
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while creating the user: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint (no authentication required)."""
    return {"status": "healthy"}

