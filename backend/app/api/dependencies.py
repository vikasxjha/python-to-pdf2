"""
API dependencies and dependency injection.
"""

from fastapi import Request
from app.core.config import settings


def get_request_id(request: Request) -> str:
    """Get the request ID from the request state."""
    return getattr(request.state, "request_id", "unknown")


def get_settings():
    """Get application settings."""
    return settings