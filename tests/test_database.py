"""
Integration tests for database operations.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.models.orm_models import Base, UserProfile, Document, Skill, Vacancy, Application
from src.db.repository import (
    UserProfileRepository, DocumentRepository, SkillRepository,
    VacancyRepository, ApplicationRepository
)
from src.models.pydantic_models import (
    UserProfileCreate, DocumentCreate, SkillCreate,
    VacancyCreate, ApplicationCreate, DocumentType, VacancySource, ApplicationStatus
)


@pytest.fixture
def test_db():
    """Create a test database session."""
    # Create in-memory SQLite database for testing
    engine = create_engine(
        "sqlite:///:memory:",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False}
    )
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    yield session
    
    # Cleanup
    session.close()
    Base.metadata.drop_all(bind=engine)


class TestUserProfileRepository:
    """Test UserProfileRepository operations."""
    
    def test_create_user_profile(self, test_db):
        """Test creating a user profile."""
        repo = UserProfileRepository(UserProfile, test_db)
        
        user_data = UserProfileCreate(email="test@example.com")
        user = repo.create(user_data)
        
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.created_at is not None
    
    def test_get_user_by_email(self, test_db):
        """Test getting user by email."""
        repo = UserProfileRepository(UserProfile, test_db)
        
        # Create user
        user_data = UserProfileCreate(email="test@example.com")
        created_user = repo.create(user_data)
        
        # Get user by email
        found_user = repo.get_by_email("test@example.com")
        
        assert found_user is not None
        assert found_user.id == created_user.id
        assert found_user.email == "test@example.com"
    
    def test_get_user_by_nonexistent_email(self, test_db):
        """Test getting user by nonexistent email."""
        repo = UserProfileRepository(UserProfile, test_db)
        
        found_user = repo.get_by_email("nonexistent@example.com")
        assert found_user is None


class TestDocumentRepository:
    """Test DocumentRepository operations."""
    
    def test_create_document(self, test_db):
        """Test creating a document."""
        # First create a user
        user_repo = UserProfileRepository(UserProfile, test_db)
        user_data = UserProfileCreate(email="test@example.com")
        user = user_repo.create(user_data)
        
        # Create document
        doc_repo = DocumentRepository(Document, test_db)
        doc_data = DocumentCreate(
            file_name="resume.pdf",
            document_type=DocumentType.RESUME,
            content_hash="abc123",
            file_content=b"fake pdf content"
        )
        doc = doc_repo.create(doc_data)
        
        # Set user_profile_id manually since it's not in the create data
        doc.user_profile_id = user.id
        test_db.commit()
        
        assert doc.id is not None
        assert doc.file_name == "resume.pdf"
        assert doc.document_type == DocumentType.RESUME
        assert doc.content_hash == "abc123"
    
    def test_get_documents_by_user(self, test_db):
        """Test getting documents by user."""
        # Create user
        user_repo = UserProfileRepository(UserProfile, test_db)
        user_data = UserProfileCreate(email="test@example.com")
        user = user_repo.create(user_data)
        
        # Create documents
        doc_repo = DocumentRepository(Document, test_db)
        doc1_data = DocumentCreate(
            file_name="resume.pdf",
            document_type=DocumentType.RESUME,
            content_hash="abc123",
            file_content=b"fake pdf content"
        )
        doc1 = doc_repo.create(doc1_data)
        doc1.user_profile_id = user.id
        
        doc2_data = DocumentCreate(
            file_name="project.docx",
            document_type=DocumentType.PROJECT_DESCRIPTION,
            content_hash="def456",
            file_content=b"fake docx content"
        )
        doc2 = doc_repo.create(doc2_data)
        doc2.user_profile_id = user.id
        
        test_db.commit()
        
        # Get documents by user
        user_docs = doc_repo.get_by_user(user.id)
        
        assert len(user_docs) == 2
        assert any(doc.file_name == "resume.pdf" for doc in user_docs)
        assert any(doc.file_name == "project.docx" for doc in user_docs)


class TestVacancyRepository:
    """Test VacancyRepository operations."""
    
    def test_create_vacancy(self, test_db):
        """Test creating a vacancy."""
        repo = VacancyRepository(Vacancy, test_db)
        
        vacancy_data = VacancyCreate(
            external_id="12345",
            source=VacancySource.LINKEDIN,
            title="Python Developer",
            company_name="Test Company",
            location="Remote",
            description_text="Great Python job",
            url="https://linkedin.com/jobs/12345",
            salary_range="$80k-120k",
            job_level="Senior",
            visa_sponsorship_available=True
        )
        vacancy = repo.create(vacancy_data)
        
        assert vacancy.id is not None
        assert vacancy.external_id == "12345"
        assert vacancy.source == VacancySource.LINKEDIN
        assert vacancy.title == "Python Developer"
        assert vacancy.visa_sponsorship_available is True
    
    def test_get_vacancy_by_external_id(self, test_db):
        """Test getting vacancy by external ID and source."""
        repo = VacancyRepository(Vacancy, test_db)
        
        # Create vacancy
        vacancy_data = VacancyCreate(
            external_id="12345",
            source=VacancySource.LINKEDIN,
            title="Python Developer",
            company_name="Test Company",
            location="Remote",
            description_text="Great Python job",
            url="https://linkedin.com/jobs/12345"
        )
        created_vacancy = repo.create(vacancy_data)
        
        # Get vacancy by external ID
        found_vacancy = repo.get_by_external_id("12345", VacancySource.LINKEDIN)
        
        assert found_vacancy is not None
        assert found_vacancy.id == created_vacancy.id
        assert found_vacancy.external_id == "12345"
        assert found_vacancy.source == VacancySource.LINKEDIN


class TestApplicationRepository:
    """Test ApplicationRepository operations."""
    
    def test_create_application(self, test_db):
        """Test creating an application."""
        # Create user and vacancy first
        user_repo = UserProfileRepository(UserProfile, test_db)
        user_data = UserProfileCreate(email="test@example.com")
        user = user_repo.create(user_data)
        
        vacancy_repo = VacancyRepository(Vacancy, test_db)
        vacancy_data = VacancyCreate(
            external_id="12345",
            source=VacancySource.LINKEDIN,
            title="Python Developer",
            company_name="Test Company",
            location="Remote",
            description_text="Great Python job",
            url="https://linkedin.com/jobs/12345"
        )
        vacancy = vacancy_repo.create(vacancy_data)
        
        # Create application
        app_repo = ApplicationRepository(Application, test_db)
        app_data = ApplicationCreate(
            vacancy_id=vacancy.id,
            user_profile_id=user.id,
            status=ApplicationStatus.PENDING,
            notes="Interested in this role"
        )
        app = app_repo.create(app_data)
        
        assert app.id is not None
        assert app.vacancy_id == vacancy.id
        assert app.user_profile_id == user.id
        assert app.status == ApplicationStatus.PENDING
        assert app.notes == "Interested in this role"
    
    def test_get_application_stats(self, test_db):
        """Test getting application statistics."""
        # Create user
        user_repo = UserProfileRepository(UserProfile, test_db)
        user_data = UserProfileCreate(email="test@example.com")
        user = user_repo.create(user_data)
        
        # Create vacancy
        vacancy_repo = VacancyRepository(Vacancy, test_db)
        vacancy_data = VacancyCreate(
            external_id="12345",
            source=VacancySource.LINKEDIN,
            title="Python Developer",
            company_name="Test Company",
            location="Remote",
            description_text="Great Python job",
            url="https://linkedin.com/jobs/12345"
        )
        vacancy = vacancy_repo.create(vacancy_data)
        
        # Create applications with different statuses
        app_repo = ApplicationRepository(Application, test_db)
        
        app1_data = ApplicationCreate(
            vacancy_id=vacancy.id,
            user_profile_id=user.id,
            status=ApplicationStatus.SENT
        )
        app_repo.create(app1_data)
        
        app2_data = ApplicationCreate(
            vacancy_id=vacancy.id,
            user_profile_id=user.id,
            status=ApplicationStatus.PENDING
        )
        app_repo.create(app2_data)
        
        # Get stats
        stats = app_repo.get_application_stats(user.id)
        
        assert stats['total_applications'] == 2
        assert stats['sent_count'] == 1
        assert stats['pending_count'] == 1
        assert stats['canceled_count'] == 0
        assert stats['viewed_count'] == 0
