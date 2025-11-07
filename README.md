# Voice Email Backend

FastAPI backend service for storing user information from email with PostgreSQL database.

## Features

- FastAPI REST API
- PostgreSQL database with SQLAlchemy ORM
- Email validation using Pydantic
- CORS enabled for specified origins
- Docker containerization with UV package manager
- Railway deployment ready

## Database Schema

**Table: users**

- `user_email` (VARCHAR, PRIMARY KEY) - User's email address
- `created_at` (TIMESTAMP) - Auto-generated timestamp
- `room_id` (VARCHAR) - Room identifier

## API Endpoints

### POST /users

Create a new user entry.

**Request Body:**

```json
{
	"user_email": "user@example.com",
	"room_id": "room123"
}
```

**Success Response (201):**

```json
{
	"user_email": "user@example.com",
	"created_at": "2025-11-07T10:30:00Z",
	"room_id": "room123"
}
```

**Error Response (400):**

```json
{
	"detail": "User with email 'user@example.com' already exists. Each email can only be registered once."
}
```

### GET /

Health check endpoint.

### GET /health

Health check endpoint.

## Local Development

### Prerequisites

- Docker and Docker Compose installed
- UV package manager (optional, only needed for non-Docker development)

### Using Docker Compose (Recommended)

1. Clone the repository
2. Copy environment variables:

   ```bash
   cp .env.example .env
   ```

3. Start the services:

   ```bash
   docker-compose up --build
   ```

4. The API will be available at `http://localhost:8000`
5. PostgreSQL will be running on `localhost:5432`

6. Access API documentation at `http://localhost:8000/docs`

### Without Docker

1. Install UV package manager:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. Install dependencies:

   ```bash
   uv pip install -r pyproject.toml
   ```

3. Set up PostgreSQL database and configure `.env` file

4. Run the application:
   ```bash
   uvicorn main:app --reload
   ```

## Railway Deployment

### Step 1: Prepare Your Repository

1. Push this code to a GitHub repository

### Step 2: Create Railway Project

1. Go to [Railway](https://railway.app)
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Choose your repository

### Step 3: Add PostgreSQL Database

1. In your Railway project dashboard, click "New"
2. Select "Database" → "Add PostgreSQL"
3. Railway will automatically link the database to the service if you add the `DATABASE_URL` environment variable in the app variables.

### Step 4: Configure Service

1. Railway will automatically detect the `Dockerfile` and build your application
2. The service will be exposed on Railway's domain
3. No additional environment variables needed - `DATABASE_URL` is auto-injected

### Step 5: Verify Deployment

1. Once deployed, Railway will provide a URL (e.g., `https://your-app.railway.app`)
2. Test the API at `https://your-app.railway.app/docs`

## CORS Configuration

The API allows requests from:

- `http://localhost:3000` (local development)
- `https://voice.evergrovelabs.com` (production frontend)

## Technology Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Package Manager:** UV (by Astral)
- **Validation:** Pydantic
- **Server:** Uvicorn
- **Containerization:** Docker
- **Deployment:** Railway

## Project Structure

```
.
├── main.py              # FastAPI application
├── database.py          # Database connection management
├── models.py            # SQLAlchemy models
├── schemas.py           # Pydantic schemas
├── pyproject.toml       # UV dependencies
├── Dockerfile           # Multi-stage Docker build
├── docker-compose.yml   # Local development setup
├── .env.example         # Environment variables template
└── README.md           # This file
```

## Development Notes

- Email addresses must be unique (used as primary key)
- Email format is validated using Pydantic's `EmailStr`
- Timestamps are automatically generated on creation
- The database tables are created automatically on application startup

## Testing the API

### Using curl:

```bash
# Create a user
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "user_email": "test@example.com",
    "room_id": "room123"
  }'

# Try creating duplicate (should fail)
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "user_email": "test@example.com",
    "room_id": "room456"
  }'
```

### Using the interactive docs:

Visit `http://localhost:8000/docs` for Swagger UI with interactive API testing.

## License

MIT
