"""
Database initialization and session management.
"""
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session

from app.config import get_settings

settings = get_settings()

# Create database engine with connection pooling
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,  # Verify connection is alive before using
    echo=settings.debug,
)

# Enable UUID support if using postgres-native UUIDs
@event.listens_for(engine, "connect")
def receive_connect(dbapi_connection, connection_record):  # type: ignore
    """Set up postgres connection."""
    try:
        dbapi_connection.set_isolation_level(0)
    except Exception:
        pass


# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency to get database session.
    Yields a session and closes it after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
