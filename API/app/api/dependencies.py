# FastAPI dependency injection helpers
# This module will expose dependencies like database connections and storage clients.

from fastapi import Depends
from app.core.config import settings


def get_settings():
    """Return application settings for dependency injection."""
    return settings

