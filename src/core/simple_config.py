"""
Simple Configuration Management for Job Search Assistant

This module handles basic application configuration using environment variables.
"""

import os
from typing import Optional


class Settings:
    """Application settings loaded from environment variables."""
    
    def __init__(self):
        # Application Configuration
        self.app_name = os.getenv("APP_NAME", "Job Search Assistant")
        self.app_version = os.getenv("APP_VERSION", "1.0.0")
        self.debug = os.getenv("DEBUG", "False").lower() == "true"
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        
        # Database Configuration
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./jobsearch.db")
        
        # LLM Configuration
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        self.openrouter_base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        
        # Notification Configuration
        # Email
        self.smtp_server = os.getenv("SMTP_SERVER")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.notification_email = os.getenv("NOTIFICATION_EMAIL")
        
        # Telegram
        self.telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.telegram_chat_id = os.getenv("TELEGRAM_CHAT_ID")
        
        # Scraping Configuration
        self.scraping_delay = int(os.getenv("SCRAPING_DELAY", "2"))
        self.max_vacancies_per_source = int(os.getenv("MAX_VACANCIES_PER_SOURCE", "50"))
        
        # Document Processing
        self.max_file_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
        self.allowed_file_types = os.getenv("ALLOWED_FILE_TYPES", "pdf,docx").split(",")
        
        # Security
        self.secret_key = os.getenv("SECRET_KEY", "default-secret-key-change-in-production")


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()


def get_database_url() -> str:
    """Get the database URL from settings."""
    return get_settings().database_url


def is_database_configured() -> bool:
    """Check if database is properly configured."""
    settings = get_settings()
    return bool(settings.database_url)


def is_llm_configured() -> bool:
    """Check if LLM is properly configured."""
    settings = get_settings()
    return bool(settings.openai_api_key or settings.openrouter_api_key)


def is_notification_configured() -> bool:
    """Check if any notification method is configured."""
    settings = get_settings()
    email_configured = all([
        settings.smtp_server,
        settings.smtp_username,
        settings.smtp_password,
        settings.notification_email
    ])
    telegram_configured = bool(settings.telegram_bot_token and settings.telegram_chat_id)
    return email_configured or telegram_configured


def validate_configuration() -> dict:
    """Validate the current configuration and return status."""
    return {
        "database": is_database_configured(),
        "llm": is_llm_configured(),
        "notifications": is_notification_configured(),
        "email": bool(get_settings().smtp_server and get_settings().smtp_username),
        "telegram": bool(get_settings().telegram_bot_token and get_settings().telegram_chat_id)
    }
