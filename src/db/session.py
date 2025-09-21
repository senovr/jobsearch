"""
Database Session Management for Job Search Assistant

This module handles database connections, session management, and connection pooling.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from contextlib import contextmanager
from typing import Generator
import logging

from src.core.simple_config import get_settings, is_database_configured, get_database_url
from src.models.orm_models import Base

logger = logging.getLogger(__name__)

# Global engine and session factory
_engine = None
_SessionLocal = None


def get_engine():
    """Get or create the database engine."""
    global _engine
    
    if _engine is None:
        if not is_database_configured():
            raise ValueError("Database not configured. Please set DATABASE_URL environment variable.")
        
        database_url = get_database_url()
        
        # Configure engine based on database type
        if database_url.startswith("sqlite"):
            # SQLite configuration for testing
            _engine = create_engine(
                database_url,
                poolclass=StaticPool,
                connect_args={"check_same_thread": False},
                echo=False  # Set to True for SQL debugging
            )
        else:
            # PostgreSQL configuration
            _engine = create_engine(
                database_url,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                echo=False  # Set to True for SQL debugging
            )
    
    return _engine


def get_session_factory():
    """Get or create the session factory."""
    global _SessionLocal
    
    if _SessionLocal is None:
        engine = get_engine()
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    return _SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to get database session.
    This is used as a FastAPI dependency.
    """
    session_factory = get_session_factory()
    session = session_factory()
    
    try:
        yield session
    except Exception as e:
        logger.error(f"Database session error: {e}")
        session.rollback()
        raise
    finally:
        session.close()


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.
    Use this for non-FastAPI contexts.
    """
    session_factory = get_session_factory()
    session = session_factory()
    
    try:
        yield session
        session.commit()
    except Exception as e:
        logger.error(f"Database session error: {e}")
        session.rollback()
        raise
    finally:
        session.close()


def create_tables():
    """Create all database tables."""
    try:
        engine = get_engine()
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise


def drop_tables():
    """Drop all database tables."""
    try:
        engine = get_engine()
        Base.metadata.drop_all(bind=engine)
        logger.info("Database tables dropped successfully")
    except Exception as e:
        logger.error(f"Error dropping database tables: {e}")
        raise


def test_connection() -> bool:
    """Test database connection."""
    try:
        with get_db_session() as session:
            from sqlalchemy import text
            session.execute(text("SELECT 1"))
        logger.info("Database connection test successful")
        return True
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
        return False


def get_connection_info() -> dict:
    """Get database connection information."""
    try:
        engine = get_engine()
        url = str(engine.url)
        
        # Mask password in URL for logging
        if "@" in url and "://" in url:
            parts = url.split("://")
            if len(parts) == 2:
                protocol = parts[0]
                rest = parts[1]
                if "@" in rest:
                    user_pass, host_db = rest.split("@", 1)
                    if ":" in user_pass:
                        user, _ = user_pass.split(":", 1)
                        masked_url = f"{protocol}://{user}:***@{host_db}"
                    else:
                        masked_url = f"{protocol}://{user_pass}@{host_db}"
                else:
                    masked_url = url
            else:
                masked_url = url
        else:
            masked_url = url
        
        return {
            "url": masked_url,
            "driver": engine.dialect.name,
            "pool_size": getattr(engine.pool, 'size', None),
            "max_overflow": getattr(engine.pool, '_max_overflow', None)
        }
    except Exception as e:
        logger.error(f"Error getting connection info: {e}")
        return {"error": str(e)}


# Initialize database on module import
def initialize_database():
    """Initialize the database connection and create tables if needed."""
    try:
        if is_database_configured():
            # Test connection first
            if test_connection():
                logger.info("Database initialized successfully")
            else:
                logger.warning("Database connection test failed")
        else:
            logger.warning("Database not configured")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")


# Auto-initialize when module is imported
if __name__ != "__main__":
    initialize_database()
