# LAN Share Backend

A FastAPI-based backend for LAN file sharing application.

## Requirements

- Python 3.10+
- MySQL Database
- See `requirements.txt` for dependencies

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables in `.env`:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=myshare_db
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://192.168.29.1:3000
```

3. Run the application:
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

- `core/` - Core configuration and utilities
- `models/` - SQLAlchemy database models
- `crud/` - Database operations
- `schema/` - Pydantic schemas for validation
- `service/` - Business logic services
- `endpoints/` - API route handlers
- `db/` - Database configuration
- `utility/` - Helper utilities

## Features

- Device discovery on local network
- Device pairing with PIN verification
- File transfer between devices
- Chunked file upload
- Share links
- Audit logging
- Real-time notifications
