# Database Migration Guide

## Overview

This guide explains how to apply the database migration that changes the schema from email-based primary key to room_id-based primary key.

## What Changed

### Old Schema
- Primary Key: `user_email`
- Fields: `user_email`, `room_id`, `created_at`

### New Schema
- Primary Key: `room_id`
- Fields: `room_id`, `user_name`, `phone_number`, `user_email`, `created_at`, `updated_at`
- All user fields (name, phone, email) are now optional
- At least one user field must be provided

## Migration Strategy

**⚠️ WARNING: This migration will DROP the existing users table and all data in it.**

This is acceptable for the current stage as there is minimal production data.

## Running the Migration

### On Railway (Production)

1. **Push the code to Railway:**
   ```bash
   git add .
   git commit -m "Add Alembic migrations and update user schema"
   git push
   ```

2. **SSH into Railway container (or use Railway CLI):**
   ```bash
   railway run bash
   ```

3. **Run the migration:**
   ```bash
   alembic upgrade head
   ```

### Locally (for testing)

#### Option 1: Run from your local machine (Recommended)

1. **Ensure Docker containers are running:**
   ```bash
   docker compose up -d
   ```

2. **Ensure your DATABASE_URL is set in .env:**
   ```bash
   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/voice_email_db
   ```

3. **Run the migration using uv:**
   ```bash
   uv run alembic upgrade head
   ```

#### Option 2: Run inside the Docker container

1. **Ensure Docker containers are running:**
   ```bash
   docker compose up -d
   ```

2. **Execute the migration in the backend container:**
   ```bash
   docker compose exec backend alembic upgrade head
   ```

   Note: This requires the backend container to be running and have alembic files copied (which is configured in the Dockerfile).

## Verifying the Migration

### Check migration status

Check which migrations have been applied:

```bash
# Locally
uv run alembic current

# Or in Docker container
docker compose exec backend alembic current
```

### Verify in the database

1. **Connect to the PostgreSQL database container:**
   ```bash
   docker compose exec db psql -U postgres -d voice_email_db
   ```

2. **Check the tables exist:**
   ```sql
   \dt
   ```

   You should see:
   - `alembic_version` (tracks which migrations are applied)
   - `users` (existing table)

3. **Verify the emails table structure:**
   ```sql
   \d emails
   ```

   Should show:
   ```
      Column      |           Type           | Nullable | Default
   ---------------+--------------------------+----------+---------
    room_id       | character varying        | not null |
    user_name     | character varying        |          |
    phone_number  | character varying        |          |
    user_email    | character varying        |          |
    created_at    | timestamp with time zone | not null | now()
    updated_at    | timestamp with time zone | not null | now()
   Indexes:
       "emails_pkey" PRIMARY KEY, btree (room_id)
   ```

4. **Check the users table still exists:**
   ```sql
   \d users
   ```

5. **Exit psql:**
   ```sql
   \q
   ```

## API Changes

### Before
```json
POST /api/users
{
  "user_email": "user@example.com",
  "room_id": "voice_assistant_room_1234"
}
```

### After
```json
POST /api/users
{
  "room_id": "voice_assistant_room_1234",
  "user_name": "John Doe",           // optional
  "phone_number": "+1234567890",      // optional
  "user_email": "user@example.com"    // optional
}

// At least one of user_name, phone_number, or user_email is required
```

## Upsert Behavior

The API now supports upsert (update if exists, insert if new):

1. **First call** (room creation with name/phone):
   ```json
   {
     "room_id": "room_123",
     "user_name": "John Doe",
     "phone_number": "+1234567890"
   }
   ```
   → Creates new user record

2. **Second call** (adding email after call ends):
   ```json
   {
     "room_id": "room_123",
     "user_email": "john@example.com"
   }
   ```
   → Updates existing user record with email

## Rollback

If you need to rollback the migration:

```bash
alembic downgrade -1
```

**⚠️ WARNING: Rollback will also drop data as it recreates the old schema.**

## Future Migrations

To create new migrations:

```bash
# Automatic migration generation (requires database connection)
alembic revision --autogenerate -m "description_of_change"

# Manual migration (no database connection needed)
alembic revision -m "description_of_change"
```

Then edit the generated file in `alembic/versions/` and run:

```bash
alembic upgrade head
```
