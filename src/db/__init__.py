# Database Layer - Session management and repository pattern

from .session import (
    get_engine,
    get_session_factory,
    get_db,
    get_db_session,
    create_tables,
    drop_tables,
    test_connection,
    get_connection_info,
    initialize_database
)

from .repository import (
    BaseRepository,
    UserProfileRepository,
    DocumentRepository,
    SkillRepository,
    VacancyRepository,
    ApplicationRepository,
    GeneratedDocumentRepository,
    ErrorLogRepository,
    get_repository
)

__all__ = [
    # Session management
    "get_engine",
    "get_session_factory", 
    "get_db",
    "get_db_session",
    "create_tables",
    "drop_tables",
    "test_connection",
    "get_connection_info",
    "initialize_database",
    
    # Repository pattern
    "BaseRepository",
    "UserProfileRepository",
    "DocumentRepository", 
    "SkillRepository",
    "VacancyRepository",
    "ApplicationRepository",
    "GeneratedDocumentRepository",
    "ErrorLogRepository",
    "get_repository",
]
