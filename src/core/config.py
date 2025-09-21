"""
Configuration Management for Job Search Assistant

This module handles all application configuration including database settings,
API keys, and other environment variables.
"""

import os
from typing import Optional
from pydantic import BaseSettings, Field
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application Configuration
    app_name: str = Field(default="Job Search Assistant", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Database Configuration
    database_url: str = Field(..., env="DATABASE_URL")
    
    # LLM Configuration
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    openrouter_api_key: Optional[str] = Field(default=None, env="OPENROUTER_API_KEY")
    openrouter_base_url: str = Field(default="https://openrouter.ai/api/v1", env="OPENROUTER_BASE_URL")
    
    # Notification Configuration
    # Email
    smtp_server: Optional[str] = Field(default=None, env="SMTP_SERVER")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    smtp_username: Optional[str] = Field(default=None, env="SMTP_USERNAME")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    notification_email: Optional[str] = Field(default=None, env="NOTIFICATION_EMAIL")
    
    # Telegram
    telegram_bot_token: Optional[str] = Field(default=None, env="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: Optional[str] = Field(default=None, env="TELEGRAM_CHAT_ID")
    
    # Scraping Configuration
    scraping_delay: int = Field(default=2, env="SCRAPING_DELAY")
    max_vacancies_per_source: int = Field(default=50, env="MAX_VACANCIES_PER_SOURCE")
    
    # Document Processing
    max_file_size_mb: int = Field(default=10, env="MAX_FILE_SIZE_MB")
    allowed_file_types: str = Field(default="pdf,docx", env="ALLOWED_FILE_TYPES")
    
    # Security
    secret_key: str = Field(..., env="SECRET_KEY")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get application settings with caching."""
    return Settings()


# Database configuration helpers
def get_database_url() -> str:
    """Get the database URL from settings."""
    return get_settings().database_url


def is_database_configured() -> bool:
    """Check if database is properly configured."""
    try:
        settings = get_settings()
        return bool(settings.database_url)
    except Exception:
        return False


# LLM configuration helpers
def get_llm_config() -> dict:
    """Get LLM configuration."""
    settings = get_settings()
    
    if settings.openai_api_key:
        return {
            "provider": "openai",
            "api_key": settings.openai_api_key,
            "base_url": "https://api.openai.com/v1"
        }
    elif settings.openrouter_api_key:
        return {
            "provider": "openrouter",
            "api_key": settings.openrouter_api_key,
            "base_url": settings.openrouter_base_url
        }
    else:
        raise ValueError("No LLM API key configured. Please set OPENAI_API_KEY or OPENROUTER_API_KEY")


def is_llm_configured() -> bool:
    """Check if LLM is properly configured."""
    try:
        get_llm_config()
        return True
    except ValueError:
        return False


# Notification configuration helpers
def get_email_config() -> Optional[dict]:
    """Get email notification configuration."""
    settings = get_settings()
    
    if all([settings.smtp_server, settings.smtp_username, settings.smtp_password, settings.notification_email]):
        return {
            "server": settings.smtp_server,
            "port": settings.smtp_port,
            "username": settings.smtp_username,
            "password": settings.smtp_password,
            "email": settings.notification_email
        }
    return None


def get_telegram_config() -> Optional[dict]:
    """Get Telegram notification configuration."""
    settings = get_settings()
    
    if settings.telegram_bot_token and settings.telegram_chat_id:
        return {
            "bot_token": settings.telegram_bot_token,
            "chat_id": settings.telegram_chat_id
        }
    return None


def is_notification_configured() -> bool:
    """Check if any notification method is configured."""
    return bool(get_email_config() or get_telegram_config())


# File processing helpers
def get_allowed_file_types() -> list:
    """Get list of allowed file types."""
    settings = get_settings()
    return [ext.strip().lower() for ext in settings.allowed_file_types.split(",")]


def get_max_file_size_bytes() -> int:
    """Get maximum file size in bytes."""
    settings = get_settings()
    return settings.max_file_size_mb * 1024 * 1024


# Validation helpers
def validate_configuration() -> dict:
    """Validate the current configuration and return status."""
    status = {
        "database": is_database_configured(),
        "llm": is_llm_configured(),
        "notifications": is_notification_configured(),
        "email": bool(get_email_config()),
        "telegram": bool(get_telegram_config())
    }
    
    return status
