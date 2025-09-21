"""
Database Initialization Script for Job Search Assistant

This script handles database initialization, table creation, and basic setup.
"""

import logging
import sys
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent.parent
sys.path.insert(0, str(src_path))

from src.core.config import get_settings, validate_configuration
from src.db.session import create_tables, test_connection, get_connection_info
from src.db.repository import UserProfileRepository
from src.db import get_db_session

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_database():
    """Initialize the database with tables and basic data."""
    try:
        # Validate configuration
        config_status = validate_configuration()
        logger.info(f"Configuration status: {config_status}")
        
        if not config_status["database"]:
            logger.error("Database not configured. Please set DATABASE_URL environment variable.")
            return False
        
        # Test connection
        if not test_connection():
            logger.error("Database connection test failed.")
            return False
        
        # Create tables
        logger.info("Creating database tables...")
        create_tables()
        logger.info("Database tables created successfully.")
        
        # Get connection info
        conn_info = get_connection_info()
        logger.info(f"Database connection info: {conn_info}")
        
        return True
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return False


def create_default_user():
    """Create a default user profile for testing."""
    try:
        with get_db_session() as db:
            user_repo = UserProfileRepository(db)
            
            # Check if default user exists
            existing_user = user_repo.get_by_email("admin@jobsearch.local")
            if existing_user:
                logger.info("Default user already exists.")
                return True
            
            # Create default user
            from src.models.pydantic_models import UserProfileCreate
            default_user = UserProfileCreate(email="admin@jobsearch.local")
            user = user_repo.create(default_user)
            
            logger.info(f"Default user created with ID: {user.id}")
            return True
            
    except Exception as e:
        logger.error(f"Error creating default user: {e}")
        return False


def main():
    """Main initialization function."""
    logger.info("Starting database initialization...")
    
    # Initialize database
    if not init_database():
        logger.error("Database initialization failed.")
        sys.exit(1)
    
    # Create default user
    if not create_default_user():
        logger.error("Failed to create default user.")
        sys.exit(1)
    
    logger.info("Database initialization completed successfully!")


if __name__ == "__main__":
    main()
