"""Health check endpoint"""
from fastapi import APIRouter
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger("health")


@router.get("/health")
async def health_check():
    """
    Health check endpoint
    
    Returns:
        Status information about the service
    """
    return {
        "status": "healthy",
        "service": "RAG Chatbot System",
        "version": "1.0.0"
    }


@router.get("/")
async def root():
    """Root endpoint redirect to docs"""
    return {
        "message": "RAG Chatbot System API",
        "docs": "/docs",
        "health": "/api/v1/health"
    }
