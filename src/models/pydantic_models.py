"""
Pydantic Models for Job Search Assistant

This module defines all Pydantic models for data validation and API contracts.
These models ensure type safety and data integrity across the application.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum


# --- Base Models & Enums ---

class DocumentType(str, Enum):
    """Types of documents that can be uploaded."""
    RESUME = "resume"
    PROJECT_DESCRIPTION = "project_description"
    OTHER = "other"


class VacancySource(str, Enum):
    """Sources from which job vacancies are scraped."""
    LINKEDIN = "linkedin"
    INDEED = "indeed"


class ApplicationStatus(str, Enum):
    """Status of job applications."""
    PENDING = "pending"  # Vacancy saved, but no action taken
    SENT = "sent"
    CANCELED = "canceled"
    VIEWED = "viewed"


class GeneratedDocFormat(str, Enum):
    """Formats for generated documents."""
    DOCX = "docx"
    MARKDOWN = "markdown"


class LogLevel(str, Enum):
    """Logging levels for error tracking."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


# --- User Profile & Documents ---

class UserProfileBase(BaseModel):
    """Base user profile model."""
    email: str = Field(..., description="User's email address")
    # TODO: Add authentication fields post-MVP decision
    # password_hash: str


class UserProfileCreate(UserProfileBase):
    """Model for creating a new user profile."""
    pass


class UserProfile(UserProfileBase):
    """Complete user profile model with database fields."""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# --- Document Models ---

class DocumentBase(BaseModel):
    """Base document model."""
    file_name: str = Field(..., description="Original filename of the document")
    document_type: DocumentType = Field(..., description="Type of document")
    content_hash: str = Field(..., description="SHA256 hash to detect changes")


class DocumentCreate(DocumentBase):
    """Model for creating a new document."""
    file_content: bytes = Field(..., description="The actual file content for creation")


class Document(DocumentBase):
    """Complete document model with database fields."""
    id: int
    user_profile_id: int
    uploaded_at: datetime

    class Config:
        from_attributes = True


# --- Skills Models ---

class SkillBase(BaseModel):
    """Base skill model."""
    name: str = Field(..., description="Name of the skill")
    context: Optional[str] = Field(None, description="Where the skill was found")


class SkillCreate(SkillBase):
    """Model for creating a new skill."""
    pass


class Skill(SkillBase):
    """Complete skill model with database fields."""
    id: int
    is_confirmed: bool = Field(False, description="Whether the user has confirmed this skill")
    source_document_id: int

    class Config:
        from_attributes = True


class SkillConfirmation(BaseModel):
    """Model for confirming/rejecting skills."""
    skill_id: int
    is_confirmed: bool


# --- Vacancy Models ---

class VacancyBase(BaseModel):
    """Base vacancy model."""
    external_id: str = Field(..., description="Unique ID from the source platform")
    source: VacancySource = Field(..., description="Source platform")
    title: str = Field(..., description="Job title")
    company_name: str = Field(..., description="Company name")
    location: str = Field(..., description="Job location")
    description_text: str = Field(..., description="Full job description")
    url: str = Field(..., description="Link to original posting")
    salary_range: Optional[str] = Field(None, description="Salary range if available")
    job_level: Optional[str] = Field(None, description="Job level (e.g., Senior, Junior)")
    visa_sponsorship_available: Optional[bool] = Field(None, description="Whether visa sponsorship is available")


class VacancyCreate(VacancyBase):
    """Model for creating a new vacancy."""
    pass


class Vacancy(VacancyBase):
    """Complete vacancy model with database fields."""
    id: int
    scraped_at: datetime
    match_score: Optional[float] = Field(None, ge=0, le=1, description="Match score from 0 to 1")

    class Config:
        from_attributes = True


class VacancyFilter(BaseModel):
    """Model for filtering vacancies."""
    source: Optional[VacancySource] = None
    location: Optional[str] = None
    visa_sponsorship: Optional[bool] = None
    min_match_score: Optional[float] = Field(None, ge=0, le=1)
    search_text: Optional[str] = None


# --- Application Tracking Models ---

class ApplicationBase(BaseModel):
    """Base application model."""
    status: ApplicationStatus = ApplicationStatus.PENDING
    notes: Optional[str] = Field(None, description="User notes about the application")


class ApplicationCreate(ApplicationBase):
    """Model for creating a new application."""
    vacancy_id: int
    user_profile_id: int


class ApplicationUpdate(BaseModel):
    """Model for updating an application."""
    status: Optional[ApplicationStatus] = None
    notes: Optional[str] = None


class Application(ApplicationBase):
    """Complete application model with database fields."""
    id: int
    vacancy_id: int
    user_profile_id: int
    last_updated_at: datetime

    class Config:
        from_attributes = True


# --- Generated Document Models ---

class GeneratedDocumentBase(BaseModel):
    """Base generated document model."""
    file_name: str = Field(..., description="Name of the generated file")
    doc_format: GeneratedDocFormat = Field(..., description="Format of the generated document")


class GeneratedDocumentCreate(GeneratedDocumentBase):
    """Model for creating a new generated document."""
    file_content: bytes = Field(..., description="The actual file content")
    application_id: int


class GeneratedDocument(GeneratedDocumentBase):
    """Complete generated document model with database fields."""
    id: int
    application_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# --- System Logging Models ---

class ErrorLogBase(BaseModel):
    """Base error log model."""
    module_name: str = Field(..., description="Name of the module where error occurred")
    level: LogLevel = Field(..., description="Severity level of the error")
    message: str = Field(..., description="Error message")
    traceback: Optional[str] = Field(None, description="Full traceback if available")


class ErrorLogCreate(ErrorLogBase):
    """Model for creating a new error log entry."""
    pass


class ErrorLog(ErrorLogBase):
    """Complete error log model with database fields."""
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True


class ErrorLogFilter(BaseModel):
    """Model for filtering error logs."""
    level: Optional[LogLevel] = None
    module_name: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


# --- API Response Models ---

class HealthCheck(BaseModel):
    """Health check response model."""
    status: str = "healthy"
    timestamp: datetime
    version: str = "1.0.0"


class ApplicationStats(BaseModel):
    """Application statistics model."""
    total_applications: int
    sent_count: int
    pending_count: int
    canceled_count: int
    viewed_count: int


class VacancyMatch(BaseModel):
    """Model for vacancy matching results."""
    vacancy: Vacancy
    match_score: float
    matched_skills: List[str]
    missing_skills: List[str]


# --- Notification Models ---

class NotificationSettings(BaseModel):
    """Model for notification settings."""
    email_enabled: bool = True
    telegram_enabled: bool = False
    daily_summary: bool = True
    instant_alerts: bool = False


class NotificationMessage(BaseModel):
    """Model for notification messages."""
    title: str
    message: str
    notification_type: str = "info"  # info, warning, error, success
