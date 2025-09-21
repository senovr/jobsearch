"""
Repository Pattern Implementation for Job Search Assistant

This module provides a generic repository pattern to abstract database operations
and keep business logic separate from data access.
"""

from typing import TypeVar, Generic, Type, Optional, List, Dict, Any, Union
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc
from sqlalchemy.exc import SQLAlchemyError
import logging

from src.models.orm_models import Base
from src.models.pydantic_models import (
    UserProfile, UserProfileCreate,
    Document, DocumentCreate,
    Skill, SkillCreate,
    Vacancy, VacancyCreate, VacancyFilter,
    Application, ApplicationCreate, ApplicationUpdate,
    GeneratedDocument, GeneratedDocumentCreate,
    ErrorLog, ErrorLogCreate, ErrorLogFilter
)

logger = logging.getLogger(__name__)

# Generic type for ORM models
ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Base repository class with common CRUD operations."""
    
    def __init__(self, model: Type[ModelType], db: Session):
        self.model = model
        self.db = db
    
    def get(self, id: int) -> Optional[ModelType]:
        """Get a single record by ID."""
        try:
            return self.db.query(self.model).filter(self.model.id == id).first()
        except SQLAlchemyError as e:
            logger.error(f"Error getting {self.model.__name__} with id {id}: {e}")
            raise
    
    def get_multi(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """Get multiple records with pagination."""
        try:
            return self.db.query(self.model).offset(skip).limit(limit).all()
        except SQLAlchemyError as e:
            logger.error(f"Error getting multiple {self.model.__name__}: {e}")
            raise
    
    def create(self, obj_in: CreateSchemaType) -> ModelType:
        """Create a new record."""
        try:
            if isinstance(obj_in, dict):
                create_data = obj_in
            else:
                create_data = obj_in.dict() if hasattr(obj_in, 'dict') else obj_in.__dict__
            
            db_obj = self.model(**create_data)
            self.db.add(db_obj)
            self.db.commit()
            self.db.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            logger.error(f"Error creating {self.model.__name__}: {e}")
            self.db.rollback()
            raise
    
    def update(self, id: int, obj_in: Union[UpdateSchemaType, Dict[str, Any]]) -> Optional[ModelType]:
        """Update a record by ID."""
        try:
            db_obj = self.get(id)
            if not db_obj:
                return None
            
            if isinstance(obj_in, dict):
                update_data = obj_in
            else:
                update_data = obj_in.dict(exclude_unset=True) if hasattr(obj_in, 'dict') else obj_in.__dict__
            
            for field, value in update_data.items():
                if hasattr(db_obj, field):
                    setattr(db_obj, field, value)
            
            self.db.commit()
            self.db.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            logger.error(f"Error updating {self.model.__name__} with id {id}: {e}")
            self.db.rollback()
            raise
    
    def delete(self, id: int) -> bool:
        """Delete a record by ID."""
        try:
            db_obj = self.get(id)
            if not db_obj:
                return False
            
            self.db.delete(db_obj)
            self.db.commit()
            return True
        except SQLAlchemyError as e:
            logger.error(f"Error deleting {self.model.__name__} with id {id}: {e}")
            self.db.rollback()
            raise
    
    def count(self) -> int:
        """Count total records."""
        try:
            return self.db.query(self.model).count()
        except SQLAlchemyError as e:
            logger.error(f"Error counting {self.model.__name__}: {e}")
            raise


class UserProfileRepository(BaseRepository[UserProfile, UserProfileCreate, UserProfileCreate]):
    """Repository for user profile operations."""
    
    def get_by_email(self, email: str) -> Optional[UserProfile]:
        """Get user profile by email."""
        try:
            return self.db.query(self.model).filter(self.model.email == email).first()
        except SQLAlchemyError as e:
            logger.error(f"Error getting user profile by email {email}: {e}")
            raise


class DocumentRepository(BaseRepository[Document, DocumentCreate, DocumentCreate]):
    """Repository for document operations."""
    
    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Document]:
        """Get documents by user ID."""
        try:
            return (self.db.query(self.model)
                    .filter(self.model.user_profile_id == user_id)
                    .offset(skip)
                    .limit(limit)
                    .all())
        except SQLAlchemyError as e:
            logger.error(f"Error getting documents for user {user_id}: {e}")
            raise
    
    def get_by_content_hash(self, content_hash: str) -> Optional[Document]:
        """Get document by content hash."""
        try:
            return self.db.query(self.model).filter(self.model.content_hash == content_hash).first()
        except SQLAlchemyError as e:
            logger.error(f"Error getting document by content hash: {e}")
            raise


class SkillRepository(BaseRepository[Skill, SkillCreate, SkillCreate]):
    """Repository for skill operations."""
    
    def get_by_document(self, document_id: int) -> List[Skill]:
        """Get skills by document ID."""
        try:
            return (self.db.query(self.model)
                    .filter(self.model.source_document_id == document_id)
                    .all())
        except SQLAlchemyError as e:
            logger.error(f"Error getting skills for document {document_id}: {e}")
            raise
    
    def get_confirmed_skills(self, user_id: int) -> List[Skill]:
        """Get all confirmed skills for a user."""
        try:
            return (self.db.query(self.model)
                    .join(Document)
                    .filter(Document.user_profile_id == user_id)
                    .filter(self.model.is_confirmed == True)
                    .all())
        except SQLAlchemyError as e:
            logger.error(f"Error getting confirmed skills for user {user_id}: {e}")
            raise
    
    def update_confirmation(self, skill_id: int, is_confirmed: bool) -> Optional[Skill]:
        """Update skill confirmation status."""
        try:
            skill = self.get(skill_id)
            if not skill:
                return None
            
            skill.is_confirmed = is_confirmed
            self.db.commit()
            self.db.refresh(skill)
            return skill
        except SQLAlchemyError as e:
            logger.error(f"Error updating skill confirmation {skill_id}: {e}")
            self.db.rollback()
            raise


class VacancyRepository(BaseRepository[Vacancy, VacancyCreate, VacancyCreate]):
    """Repository for vacancy operations."""
    
    def get_by_source(self, source: str, skip: int = 0, limit: int = 100) -> List[Vacancy]:
        """Get vacancies by source."""
        try:
            return (self.db.query(self.model)
                    .filter(self.model.source == source)
                    .offset(skip)
                    .limit(limit)
                    .all())
        except SQLAlchemyError as e:
            logger.error(f"Error getting vacancies by source {source}: {e}")
            raise
    
    def get_by_external_id(self, external_id: str, source: str) -> Optional[Vacancy]:
        """Get vacancy by external ID and source."""
        try:
            return (self.db.query(self.model)
                    .filter(self.model.external_id == external_id)
                    .filter(self.model.source == source)
                    .first())
        except SQLAlchemyError as e:
            logger.error(f"Error getting vacancy by external_id {external_id}: {e}")
            raise
    
    def search(self, filters: VacancyFilter, skip: int = 0, limit: int = 100) -> List[Vacancy]:
        """Search vacancies with filters."""
        try:
            query = self.db.query(self.model)
            
            if filters.source:
                query = query.filter(self.model.source == filters.source)
            
            if filters.location:
                query = query.filter(self.model.location.ilike(f"%{filters.location}%"))
            
            if filters.visa_sponsorship is not None:
                query = query.filter(self.model.visa_sponsorship_available == filters.visa_sponsorship)
            
            if filters.min_match_score is not None:
                query = query.filter(self.model.match_score >= filters.min_match_score)
            
            if filters.search_text:
                search_term = f"%{filters.search_text}%"
                query = query.filter(
                    or_(
                        self.model.title.ilike(search_term),
                        self.model.company_name.ilike(search_term),
                        self.model.description_text.ilike(search_term)
                    )
                )
            
            return query.offset(skip).limit(limit).all()
        except SQLAlchemyError as e:
            logger.error(f"Error searching vacancies: {e}")
            raise
    
    def update_match_scores(self, vacancy_scores: Dict[int, float]) -> int:
        """Update match scores for multiple vacancies."""
        try:
            updated_count = 0
            for vacancy_id, score in vacancy_scores.items():
                vacancy = self.get(vacancy_id)
                if vacancy:
                    vacancy.match_score = score
                    updated_count += 1
            
            self.db.commit()
            return updated_count
        except SQLAlchemyError as e:
            logger.error(f"Error updating match scores: {e}")
            self.db.rollback()
            raise


class ApplicationRepository(BaseRepository[Application, ApplicationCreate, ApplicationUpdate]):
    """Repository for application operations."""
    
    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Application]:
        """Get applications by user ID."""
        try:
            return (self.db.query(self.model)
                    .filter(self.model.user_profile_id == user_id)
                    .offset(skip)
                    .limit(limit)
                    .all())
        except SQLAlchemyError as e:
            logger.error(f"Error getting applications for user {user_id}: {e}")
            raise
    
    def get_by_status(self, status: str, skip: int = 0, limit: int = 100) -> List[Application]:
        """Get applications by status."""
        try:
            return (self.db.query(self.model)
                    .filter(self.model.status == status)
                    .offset(skip)
                    .limit(limit)
                    .all())
        except SQLAlchemyError as e:
            logger.error(f"Error getting applications by status {status}: {e}")
            raise
    
    def get_application_stats(self, user_id: int) -> Dict[str, int]:
        """Get application statistics for a user."""
        try:
            stats = {}
            total = self.db.query(self.model).filter(self.model.user_profile_id == user_id).count()
            stats['total_applications'] = total
            
            for status in ['pending', 'sent', 'canceled', 'viewed']:
                count = (self.db.query(self.model)
                        .filter(self.model.user_profile_id == user_id)
                        .filter(self.model.status == status)
                        .count())
                stats[f'{status}_count'] = count
            
            return stats
        except SQLAlchemyError as e:
            logger.error(f"Error getting application stats for user {user_id}: {e}")
            raise


class GeneratedDocumentRepository(BaseRepository[GeneratedDocument, GeneratedDocumentCreate, GeneratedDocumentCreate]):
    """Repository for generated document operations."""
    
    def get_by_application(self, application_id: int) -> List[GeneratedDocument]:
        """Get generated documents by application ID."""
        try:
            return (self.db.query(self.model)
                    .filter(self.model.application_id == application_id)
                    .all())
        except SQLAlchemyError as e:
            logger.error(f"Error getting generated documents for application {application_id}: {e}")
            raise


class ErrorLogRepository(BaseRepository[ErrorLog, ErrorLogCreate, ErrorLogCreate]):
    """Repository for error log operations."""
    
    def search_logs(self, filters: ErrorLogFilter, skip: int = 0, limit: int = 100) -> List[ErrorLog]:
        """Search error logs with filters."""
        try:
            query = self.db.query(self.model)
            
            if filters.level:
                query = query.filter(self.model.level == filters.level)
            
            if filters.module_name:
                query = query.filter(self.model.module_name == filters.module_name)
            
            if filters.start_date:
                query = query.filter(self.model.timestamp >= filters.start_date)
            
            if filters.end_date:
                query = query.filter(self.model.timestamp <= filters.end_date)
            
            return query.order_by(desc(self.model.timestamp)).offset(skip).limit(limit).all()
        except SQLAlchemyError as e:
            logger.error(f"Error searching error logs: {e}")
            raise


# Repository factory function
def get_repository(repository_type: str, db: Session):
    """Factory function to get repository instances."""
    repositories = {
        'user_profile': UserProfileRepository,
        'document': DocumentRepository,
        'skill': SkillRepository,
        'vacancy': VacancyRepository,
        'application': ApplicationRepository,
        'generated_document': GeneratedDocumentRepository,
        'error_log': ErrorLogRepository,
    }
    
    if repository_type not in repositories:
        raise ValueError(f"Unknown repository type: {repository_type}")
    
    return repositories[repository_type](db)
