# Data Models - Pydantic and SQLAlchemy models

from .pydantic_models import (
    # Enums
    DocumentType,
    VacancySource,
    ApplicationStatus,
    GeneratedDocFormat,
    LogLevel,
    
    # User Profile Models
    UserProfileBase,
    UserProfileCreate,
    UserProfile,
    
    # Document Models
    DocumentBase,
    DocumentCreate,
    Document,
    
    # Skill Models
    SkillBase,
    SkillCreate,
    Skill,
    SkillConfirmation,
    
    # Vacancy Models
    VacancyBase,
    VacancyCreate,
    Vacancy,
    VacancyFilter,
    
    # Application Models
    ApplicationBase,
    ApplicationCreate,
    ApplicationUpdate,
    Application,
    
    # Generated Document Models
    GeneratedDocumentBase,
    GeneratedDocumentCreate,
    GeneratedDocument,
    
    # Error Log Models
    ErrorLogBase,
    ErrorLogCreate,
    ErrorLog,
    ErrorLogFilter,
    
    # API Response Models
    HealthCheck,
    ApplicationStats,
    VacancyMatch,
    
    # Notification Models
    NotificationSettings,
    NotificationMessage,
)

from .orm_models import (
    Base,
    UserProfile as UserProfileORM,
    Document as DocumentORM,
    Skill as SkillORM,
    Vacancy as VacancyORM,
    Application as ApplicationORM,
    GeneratedDocument as GeneratedDocumentORM,
    ErrorLog as ErrorLogORM,
)

__all__ = [
    # Pydantic models
    "DocumentType",
    "VacancySource", 
    "ApplicationStatus",
    "GeneratedDocFormat",
    "LogLevel",
    "UserProfileBase",
    "UserProfileCreate", 
    "UserProfile",
    "DocumentBase",
    "DocumentCreate",
    "Document",
    "SkillBase",
    "SkillCreate",
    "Skill",
    "SkillConfirmation",
    "VacancyBase",
    "VacancyCreate",
    "Vacancy",
    "VacancyFilter",
    "ApplicationBase",
    "ApplicationCreate",
    "ApplicationUpdate",
    "Application",
    "GeneratedDocumentBase",
    "GeneratedDocumentCreate",
    "GeneratedDocument",
    "ErrorLogBase",
    "ErrorLogCreate",
    "ErrorLog",
    "ErrorLogFilter",
    "HealthCheck",
    "ApplicationStats",
    "VacancyMatch",
    "NotificationSettings",
    "NotificationMessage",
    
    # ORM models
    "Base",
    "UserProfileORM",
    "DocumentORM",
    "SkillORM",
    "VacancyORM",
    "ApplicationORM",
    "GeneratedDocumentORM",
    "ErrorLogORM",
]
