"""
Unit tests for configuration management.
"""

import pytest
import os
from unittest.mock import patch
from src.core.config import get_settings, validate_configuration, get_llm_config, get_email_config, get_telegram_config


class TestConfiguration:
    """Test configuration management."""
    
    def test_get_settings_default(self):
        """Test getting settings with default values."""
        with patch.dict(os.environ, {
            'DATABASE_URL': 'postgresql://test:test@localhost:5432/test',
            'SECRET_KEY': 'test-secret-key'
        }):
            settings = get_settings()
            assert settings.app_name == "Job Search Assistant"
            assert settings.app_version == "1.0.0"
            assert settings.debug is False
            assert settings.log_level == "INFO"
            assert settings.database_url == "postgresql://test:test@localhost:5432/test"
            assert settings.secret_key == "test-secret-key"
    
    def test_get_settings_custom(self):
        """Test getting settings with custom values."""
        with patch.dict(os.environ, {
            'APP_NAME': 'Custom App',
            'APP_VERSION': '2.0.0',
            'DEBUG': 'True',
            'LOG_LEVEL': 'DEBUG',
            'DATABASE_URL': 'postgresql://custom:custom@localhost:5432/custom',
            'SECRET_KEY': 'custom-secret-key'
        }):
            settings = get_settings()
            assert settings.app_name == "Custom App"
            assert settings.app_version == "2.0.0"
            assert settings.debug is True
            assert settings.log_level == "DEBUG"
            assert settings.database_url == "postgresql://custom:custom@localhost:5432/custom"
            assert settings.secret_key == "custom-secret-key"
    
    def test_validate_configuration(self):
        """Test configuration validation."""
        with patch.dict(os.environ, {
            'DATABASE_URL': 'postgresql://test:test@localhost:5432/test',
            'SECRET_KEY': 'test-secret-key'
        }):
            config_status = validate_configuration()
            assert config_status['database'] is True
            assert config_status['llm'] is False  # No LLM key set
            assert config_status['notifications'] is False  # No notification keys set
            assert config_status['email'] is False
            assert config_status['telegram'] is False
    
    def test_validate_configuration_with_llm(self):
        """Test configuration validation with LLM configured."""
        with patch.dict(os.environ, {
            'DATABASE_URL': 'postgresql://test:test@localhost:5432/test',
            'SECRET_KEY': 'test-secret-key',
            'OPENAI_API_KEY': 'test-openai-key'
        }):
            config_status = validate_configuration()
            assert config_status['database'] is True
            assert config_status['llm'] is True
            assert config_status['notifications'] is False
    
    def test_validate_configuration_with_notifications(self):
        """Test configuration validation with notifications configured."""
        with patch.dict(os.environ, {
            'DATABASE_URL': 'postgresql://test:test@localhost:5432/test',
            'SECRET_KEY': 'test-secret-key',
            'SMTP_SERVER': 'smtp.gmail.com',
            'SMTP_USERNAME': 'test@gmail.com',
            'SMTP_PASSWORD': 'test-password',
            'NOTIFICATION_EMAIL': 'test@gmail.com'
        }):
            config_status = validate_configuration()
            assert config_status['database'] is True
            assert config_status['llm'] is False
            assert config_status['notifications'] is True
            assert config_status['email'] is True
            assert config_status['telegram'] is False
    
    def test_get_llm_config_openai(self):
        """Test getting LLM configuration with OpenAI."""
        with patch.dict(os.environ, {
            'OPENAI_API_KEY': 'test-openai-key'
        }):
            config = get_llm_config()
            assert config['provider'] == 'openai'
            assert config['api_key'] == 'test-openai-key'
            assert config['base_url'] == 'https://api.openai.com/v1'
    
    def test_get_llm_config_openrouter(self):
        """Test getting LLM configuration with OpenRouter."""
        with patch.dict(os.environ, {
            'OPENROUTER_API_KEY': 'test-openrouter-key',
            'OPENROUTER_BASE_URL': 'https://openrouter.ai/api/v1'
        }):
            config = get_llm_config()
            assert config['provider'] == 'openrouter'
            assert config['api_key'] == 'test-openrouter-key'
            assert config['base_url'] == 'https://openrouter.ai/api/v1'
    
    def test_get_llm_config_none(self):
        """Test getting LLM configuration with no keys."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="No LLM API key configured"):
                get_llm_config()
    
    def test_get_email_config(self):
        """Test getting email configuration."""
        with patch.dict(os.environ, {
            'SMTP_SERVER': 'smtp.gmail.com',
            'SMTP_PORT': '587',
            'SMTP_USERNAME': 'test@gmail.com',
            'SMTP_PASSWORD': 'test-password',
            'NOTIFICATION_EMAIL': 'test@gmail.com'
        }):
            config = get_email_config()
            assert config is not None
            assert config['server'] == 'smtp.gmail.com'
            assert config['port'] == 587
            assert config['username'] == 'test@gmail.com'
            assert config['password'] == 'test-password'
            assert config['email'] == 'test@gmail.com'
    
    def test_get_email_config_incomplete(self):
        """Test getting email configuration with incomplete settings."""
        with patch.dict(os.environ, {
            'SMTP_SERVER': 'smtp.gmail.com',
            'SMTP_USERNAME': 'test@gmail.com'
            # Missing SMTP_PASSWORD and NOTIFICATION_EMAIL
        }):
            config = get_email_config()
            assert config is None
    
    def test_get_telegram_config(self):
        """Test getting Telegram configuration."""
        with patch.dict(os.environ, {
            'TELEGRAM_BOT_TOKEN': 'test-bot-token',
            'TELEGRAM_CHAT_ID': 'test-chat-id'
        }):
            config = get_telegram_config()
            assert config is not None
            assert config['bot_token'] == 'test-bot-token'
            assert config['chat_id'] == 'test-chat-id'
    
    def test_get_telegram_config_incomplete(self):
        """Test getting Telegram configuration with incomplete settings."""
        with patch.dict(os.environ, {
            'TELEGRAM_BOT_TOKEN': 'test-bot-token'
            # Missing TELEGRAM_CHAT_ID
        }):
            config = get_telegram_config()
            assert config is None
