"""
Unit tests for data models.
"""

import pytest
from datetime import datetime
from src.models.pydantic_models import (
    UserProfileCreate, UserProfile,
    DocumentCreate, Document,
    SkillCreate, Skill,
    VacancyCreate, Vacancy,
    ApplicationCreate, Application,
    GeneratedDocumentCreate, GeneratedDocument,
    ErrorLogCreate, ErrorLog,
    DocumentType, VacancySource, ApplicationStatus, GeneratedDocFormat, LogLevel
)


class TestPydanticModels:
    """Test Pydantic model validation and serialization."""
    
    def test_user_profile_create(self):
        """Test UserProfileCreate model."""
        user_data = {
            "email": "test@example.com"
        }
        user = UserProfileCreate(**user_data)
        assert user.email == "test@example.com"
    
    def test_user_profile(self):
        """Test UserProfile model."""
        user_data = {
            "id": 1,
            "email": "test@example.com",
            "created_at": datetime.now()
        }
        user = UserProfile(**user_data)
        assert user.id == 1
        assert user.email == "test@example.com"
        assert isinstance(user.created_at, datetime)
    
    def test_document_create(self):
        """Test DocumentCreate model."""
        doc_data = {
            "file_name": "resume.pdf",
            "document_type": DocumentType.RESUME,
            "content_hash": "abc123",
            "file_content": b"fake pdf content"
        }
        doc = DocumentCreate(**doc_data)
        assert doc.file_name == "resume.pdf"
        assert doc.document_type == DocumentType.RESUME
        assert doc.content_hash == "abc123"
        assert doc.file_content == b"fake pdf content"
    
    def test_skill_create(self):
        """Test SkillCreate model."""
        skill_data = {
            "name": "Python",
            "context": "Backend development"
        }
        skill = SkillCreate(**skill_data)
        assert skill.name == "Python"
        assert skill.context == "Backend development"
    
    def test_vacancy_create(self):
        """Test VacancyCreate model."""
        vacancy_data = {
            "external_id": "12345",
            "source": VacancySource.LINKEDIN,
            "title": "Python Developer",
            "company_name": "Test Company",
            "location": "Remote",
            "description_text": "Great Python job",
            "url": "https://linkedin.com/jobs/12345",
            "salary_range": "$80k-120k",
            "job_level": "Senior",
            "visa_sponsorship_available": True
        }
        vacancy = VacancyCreate(**vacancy_data)
        assert vacancy.external_id == "12345"
        assert vacancy.source == VacancySource.LINKEDIN
        assert vacancy.title == "Python Developer"
        assert vacancy.visa_sponsorship_available is True
    
    def test_application_create(self):
        """Test ApplicationCreate model."""
        app_data = {
            "vacancy_id": 1,
            "user_profile_id": 1,
            "status": ApplicationStatus.PENDING,
            "notes": "Interested in this role"
        }
        app = ApplicationCreate(**app_data)
        assert app.vacancy_id == 1
        assert app.user_profile_id == 1
        assert app.status == ApplicationStatus.PENDING
        assert app.notes == "Interested in this role"
    
    def test_generated_document_create(self):
        """Test GeneratedDocumentCreate model."""
        doc_data = {
            "file_name": "tailored_resume.docx",
            "doc_format": GeneratedDocFormat.DOCX,
            "file_content": b"fake docx content",
            "application_id": 1
        }
        doc = GeneratedDocumentCreate(**doc_data)
        assert doc.file_name == "tailored_resume.docx"
        assert doc.doc_format == GeneratedDocFormat.DOCX
        assert doc.application_id == 1
    
    def test_error_log_create(self):
        """Test ErrorLogCreate model."""
        log_data = {
            "module_name": "test_module",
            "level": LogLevel.ERROR,
            "message": "Test error message",
            "traceback": "Traceback (most recent call last):\n  File \"test.py\", line 1, in <module>\n    raise Exception('test')"
        }
        log = ErrorLogCreate(**log_data)
        assert log.module_name == "test_module"
        assert log.level == LogLevel.ERROR
        assert log.message == "Test error message"
        assert "Traceback" in log.traceback
    
    def test_enum_values(self):
        """Test enum values are correct."""
        assert DocumentType.RESUME == "resume"
        assert DocumentType.PROJECT_DESCRIPTION == "project_description"
        assert DocumentType.OTHER == "other"
        
        assert VacancySource.LINKEDIN == "linkedin"
        assert VacancySource.INDEED == "indeed"
        
        assert ApplicationStatus.PENDING == "pending"
        assert ApplicationStatus.SENT == "sent"
        assert ApplicationStatus.CANCELED == "canceled"
        assert ApplicationStatus.VIEWED == "viewed"
        
        assert GeneratedDocFormat.DOCX == "docx"
        assert GeneratedDocFormat.MARKDOWN == "markdown"
        
        assert LogLevel.INFO == "info"
        assert LogLevel.WARNING == "warning"
        assert LogLevel.ERROR == "error"
        assert LogLevel.CRITICAL == "critical"
