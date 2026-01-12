"""Main FastAPI application"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.logging import get_logger
from app.api import health_router, chat_router, ingest_router, config_router
from config.settings import (
    API_V1_PREFIX,
    API_TITLE,
    API_DESCRIPTION,
    API_VERSION,
    CORS_ORIGINS,
    CORS_ALLOW_CREDENTIALS,
    CORS_ALLOW_METHODS,
    CORS_ALLOW_HEADERS
)

logger = get_logger("main")

# Create FastAPI application
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=CORS_ALLOW_CREDENTIALS,
    allow_methods=CORS_ALLOW_METHODS,
    allow_headers=CORS_ALLOW_HEADERS,
)

# Include routers
app.include_router(health_router, prefix=API_V1_PREFIX, tags=["Health"])
app.include_router(chat_router, prefix=f"{API_V1_PREFIX}/chat", tags=["Chat"])
app.include_router(ingest_router, prefix=f"{API_V1_PREFIX}/ingest", tags=["Ingestion"])
app.include_router(config_router, prefix=f"{API_V1_PREFIX}/config", tags=["Configuration"])


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("=" * 60)
    logger.info(f"Starting {API_TITLE} v{API_VERSION}")
    logger.info("=" * 60)
    logger.info("Application startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("Shutting down application")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",  # Changed from 0.0.0.0 to localhost
        port=8000,
        reload=True,
        log_level="info"
    )
