"""
SQLAlchemy ORM Models for Job Search Assistant

This module defines all SQLAlchemy ORM models that map to the database schema.
These models define the database structure and relationships.
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

# Create the declarative base
Base = declarative_base()


# --- Enums ---

class DocumentTypeEnum(enum.Enum):
    """Document type enumeration for database."""
    RESUME = "resume"
    PROJECT_DESCRIPTION = "project_description"
    OTHER = "other"


class VacancySourceEnum(enum.Enum):
    """Vacancy source enumeration for database."""
    LINKEDIN = "linkedin"
    INDEED = "indeed"


class ApplicationStatusEnum(enum.Enum):
    """Application status enumeration for database."""
    PENDING = "pending"
    SENT = "sent"
    CANCELED = "canceled"
    VIEWED = "viewed"


class GeneratedDocFormatEnum(enum.Enum):
    """Generated document format enumeration for database."""
    DOCX = "docx"
    MARKDOWN = "markdown"


class LogLevelEnum(enum.Enum):
    """Log level enumeration for database."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


# --- Core Models ---

class UserProfile(Base):
    """User profile model."""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    documents = relationship("Document", back_populates="user_profile", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="user_profile", cascade="all, delete-orphan")


class Document(Base):
    """Document model for storing uploaded files."""
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    document_type = Column(SQLEnum(DocumentTypeEnum), nullable=False)
    content_hash = Column(String(64), nullable=False)  # SHA256 hash
    file_content = Column(Text, nullable=False)  # Base64 encoded content
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user_profile = relationship("UserProfile", back_populates="documents")
    skills = relationship("Skill", back_populates="source_document", cascade="all, delete-orphan")


class Skill(Base):
    """Skill model for extracted skills from documents."""
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    source_document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    name = Column(String(255), nullable=False)
    context = Column(Text, nullable=True)
    is_confirmed = Column(Boolean, default=False, nullable=False)

    # Relationships
    source_document = relationship("Document", back_populates="skills")


class Vacancy(Base):
    """Vacancy model for job postings."""
    __tablename__ = "vacancies"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(255), nullable=False, index=True)
    source = Column(SQLEnum(VacancySourceEnum), nullable=False)
    title = Column(String(500), nullable=False)
    company_name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)
    description_text = Column(Text, nullable=False)
    url = Column(String(1000), nullable=False)
    salary_range = Column(String(255), nullable=True)
    job_level = Column(String(100), nullable=True)
    visa_sponsorship_available = Column(Boolean, nullable=True)
    match_score = Column(Float, nullable=True)  # Score from 0 to 1
    scraped_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    applications = relationship("Application", back_populates="vacancy", cascade="all, delete-orphan")

    # Indexes for common queries
    __table_args__ = (
        {"extend_existing": True}
    )


class Application(Base):
    """Application model for tracking job applications."""
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=False)
    vacancy_id = Column(Integer, ForeignKey("vacancies.id"), nullable=False)
    status = Column(SQLEnum(ApplicationStatusEnum), default=ApplicationStatusEnum.PENDING, nullable=False)
    notes = Column(Text, nullable=True)
    last_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    user_profile = relationship("UserProfile", back_populates="applications")
    vacancy = relationship("Vacancy", back_populates="applications")
    generated_documents = relationship("GeneratedDocument", back_populates="application", cascade="all, delete-orphan")


class GeneratedDocument(Base):
    """Generated document model for tailored resumes and cover letters."""
    __tablename__ = "generated_documents"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    doc_format = Column(SQLEnum(GeneratedDocFormatEnum), nullable=False)
    file_content = Column(Text, nullable=False)  # Base64 encoded content
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    application = relationship("Application", back_populates="generated_documents")


class ErrorLog(Base):
    """Error log model for system logging."""
    __tablename__ = "error_logs"

    id = Column(Integer, primary_key=True, index=True)
    module_name = Column(String(100), nullable=False, index=True)
    level = Column(SQLEnum(LogLevelEnum), nullable=False, index=True)
    message = Column(Text, nullable=False)
    traceback = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    # Indexes for common queries
    __table_args__ = (
        {"extend_existing": True}
    )


# --- Database Indexes ---

# Additional indexes for performance optimization
# These are defined here for clarity, but in practice they might be created via Alembic migrations

# Vacancy indexes
# CREATE INDEX idx_vacancies_source ON vacancies(source);
# CREATE INDEX idx_vacancies_scraped_at ON vacancies(scraped_at);
# CREATE INDEX idx_vacancies_match_score ON vacancies(match_score);
# CREATE INDEX idx_vacancies_location ON vacancies(location);

# Application indexes
# CREATE INDEX idx_applications_status ON applications(status);
# CREATE INDEX idx_applications_last_updated ON applications(last_updated_at);

# Error log indexes
# CREATE INDEX idx_error_logs_module_level ON error_logs(module_name, level);
# CREATE INDEX idx_error_logs_timestamp ON error_logs(timestamp);
