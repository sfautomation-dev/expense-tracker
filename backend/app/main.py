"""
FastAPI application factory and configuration.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings, setup_logging
from app.database import engine
from app.models import Base
from app.api import categories, transactions, uploads
from app import crud

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Get settings
settings = get_settings()


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""

    app = FastAPI(
        title=settings.app_name,
        description="Backend API for Expense Categorizer",
        version="0.1.0",
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Change in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")

    # Seed default categories
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        crud.seed_default_categories(db)
        logger.info("Default categories seeded")
    finally:
        db.close()

    # Include routers
    api_prefix = settings.api_v1_prefix
    app.include_router(uploads.router, prefix=api_prefix)
    app.include_router(transactions.router, prefix=api_prefix)
    app.include_router(categories.router, prefix=api_prefix)

    # Health check
    @app.get("/health")
    async def health_check() -> dict:
        """Health check endpoint."""
        return {"status": "ok", "app": settings.app_name}

    # Root endpoint
    @app.get("/")
    async def root() -> dict:
        """Root endpoint."""
        return {
            "message": "Welcome to Expense Categorizer API",
            "docs_url": "/docs",
            "openapi_url": "/openapi.json",
        }

    logger.info(f"FastAPI app created with prefix: {api_prefix}")
    return app


# Create the app instance
app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
