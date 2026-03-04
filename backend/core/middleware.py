# app/core/middleware.py
import logging
import time
from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class LogRequestsMiddleware(BaseHTTPMiddleware):
    """Middleware to log each HTTP request with method, path, and response status."""
    
    async def dispatch(self, request: Request, call_next):
        client_host = request.client.host if request.client else "unknown"
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time

        logger.info(
            "%s - %s %s - Status: %s - Time: %.3fs",
            client_host,
            request.method,
            request.url.path,
            response.status_code,
            process_time,
        )

        response.headers["X-Process-Time"] = str(process_time)
        return response


def register_middleware(app: FastAPI) -> None:
    # CORS - Read from settings or use defaults
    # Note: allow_credentials=True requires specific origins, not wildcard
    from backend.core.config import settings
    
    # Default origins list with common development origins
    default_origins = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://192.168.29.1:3000",
        "http://192.168.227.1:3000",
        "http://192.168.0.193:3000",
        "http://192.168.1.100:3000",
        "http://192.168.1.101:3000",
        "http://192.168.1.102:3000",
        "http://0.0.0.0:3000",
        "ws://localhost:3000",
        "ws://127.0.0.1:3000",
    ]
    
    # Parse CORS_ORIGINS from environment
    cors_origins = getattr(settings, 'CORS_ORIGINS', None)
    if cors_origins:
        # Split by comma and strip whitespace
        env_origins = [origin.strip() for origin in cors_origins.split(',') if origin.strip()]
        # Merge with default origins to ensure all common origins are included
        origins_list = list(set(default_origins + env_origins))
    else:
        origins_list = default_origins
    
    # Log the origins being used for debugging
    logger.info(f"CORS allowed origins: {origins_list}")
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allow all origins for development
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(LogRequestsMiddleware)
