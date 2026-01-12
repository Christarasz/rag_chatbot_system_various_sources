"""API endpoints package"""
from .health import router as health_router
from .chat import router as chat_router
from .ingest import router as ingest_router
from .config import router as config_router

__all__ = ["health_router", "chat_router", "ingest_router", "config_router"]
