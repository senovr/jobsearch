#  Technical Specification
## [TRD-1] System Overview
This document provides the technical requirements documentation (TRD) for the "Job Application Assistant". The system is designed as a personal, automated tool to streamline the job search process. Its primary functions are to aggregate relevant job vacancies from multiple online sources (LinkedIn, Indeed), analyze the user's professional documents (resume, project descriptions) to extract key skills, and intelligently match the user's profile against job requirements.

The core of the system leverages a Large Language Model (LLM) to perform sophisticated natural language processing tasks: contextual skill extraction, vacancy-to-profile comparison, and the automated generation of tailored resumes and cover letters. The goal is to produce application materials optimized to pass through Applicant Tracking Systems (ATS) and appeal to human recruiters.

The system will operate in two modes: on-demand, triggered manually by the user, and on a scheduled basis, providing daily/weekly summaries of top opportunities. A dashboard will provide analytics on application statuses, and a notification system will keep the user informed via email or Telegram. The initial implementation is for a single-user, desktop-focused application.

## [TRD-2] Architectural Drivers
### [TRD-3] Goals
[TRD-4] Modularity: The system must be built with distinct, loosely-coupled components (e.g., Scraper, NLP Processor, Document Generator) to facilitate independent development, testing, and future upgrades. 

[TRD-5] Testability: Each component must be designed with testability in mind, enabling comprehensive unit and integration testing to ensure reliability. 

[TRD-6] Extensibility: The architecture must allow for the easy addition of new vacancy sources (beyond LinkedIn and Indeed) and new notification channels in the future. 

[TRD-7] Maintainability: The codebase must adhere to the DRY principle, utilizing strongly-typed data models and a clear separation of concerns to ensure clarity and ease of maintenance. 

[TRD-8] Efficiency: Automate the repetitive tasks of job searching and application tailoring to significantly reduce the user's manual effort. 

### [TRD-9] Constraints
[TRD-10] Backend Technology: The backend must be implemented in Python. 

[TRD-11] Frontend Technology: The user interface will be built using the NiceGUI library. 

[TRD-12] Database: PostgreSQL is the required relational database. 

[TRD-13] Deployment Environment: The application must be containerized using Docker and deployed via a CI/CD pipeline using GitHub Actions. 

[TRD-14] Configuration Management: API keys and other secrets will be managed via .env files for the initial MVP. 

[TRD-15] Scope: The initial version (MVP) is for a single-user, desktop-only experience. Multi-user support and mobile responsiveness are out of scope. 

## [TRD-16] High-Level Architecture
A modular monolithic architecture is chosen for the MVP. This approach provides simplicity for development and deployment in a single-user context while establishing clear service boundaries that would allow for future migration to a microservices architecture if required. The system is composed of several logical components that communicate internally.

[TRD-17] UI (NiceGUI): The user-facing interface for all interactions, including document upload, configuration, triggering tasks, and viewing results. 

[TRD-18] API Service (FastAPI): A lightweight API layer to expose backend functionality to the UI. While NiceGUI can directly call Python functions, structuring logic behind an API promotes a cleaner separation of concerns and simplifies testing. 

[TRD-19] Task Scheduling Service: Manages both on-demand and scheduled (cron-based) jobs. It orchestrates calls to the Scraper and Notification services. We will use the schedule library for simplicity in the MVP. 

[TRD-20] Scraping Service: Responsible for fetching job vacancy data from external sources (LinkedIn, Indeed). It will be designed with a strategy pattern to easily accommodate new sources. 

[TRD-21] NLP Service: Acts as a wrapper around the external LLM API (OpenAI/OpenRouter compatible). It handles all NLP tasks: skill extraction from documents, comparison logic, and content generation for resumes/cover letters. 

[TRD-22] Document Generation Service: Takes structured data from the NLP Service and generates final documents in DOCX or Markdown format. 

[TRD-23] Notification Service: Dispatches notifications via configured channels (Email, Telegram). 

[TRD-24] Persistence Layer (PostgreSQL): A single database to store all system data, including user documents, skills, vacancies, application tracking information, and error logs. 

### [TRD-25] Components Diagram
[TRD-26]
```mermaid
flowchart TD
    subgraph "Job Application Assistant"
        direction LR
        
        subgraph "User Interface"
            UI[NiceGUI Frontend]
        end

        subgraph "Backend Services"
            direction TB
            API[API Service - FastAPI]
            Scheduler["Task Scheduling Service<br/>(schedule lib)"]
            
            subgraph CoreLogicModules ["Core Logic Modules"]
                direction LR
                Scraper[Scraping Service]
                NLP[NLP Service]
                DocGen[Document Generation Service]
                Notifier[Notification Service]
            end

            DB[(PostgreSQL Database)]
        end
        
        UI -- "User Actions & Data Requests" --> API
        API -- "Interacts with" --> CoreLogicModules
        API -- "Reads/Writes" --> DB
        
        Scheduler -- "Triggers" --> Scraper
        Scheduler -- "Triggers" --> Notifier
        
        Scraper -- "Fetches Data" --> ExternalAPIs
        NLP -- "Processes Text" --> ExternalLLM
        Notifier -- "Sends Alerts" --> ExternalNotificationServices

        CoreLogicModules -- "Reads/Writes" --> DB
    end

    User([User]) --> UI
    
    subgraph "External Systems"
        direction TB
        ExternalAPIs[LinkedIn & Indeed APIs/Scrapers]
        ExternalLLM["LLM API<br/>(OpenAI/OpenRouter)"]
        ExternalNotificationServices[Email (SMTP) & Telegram API]
    end

    style User fill:#bbf, stroke:#333, stroke-width:2px
```

## [TRD-27] Data Architecture and Models
A relational data model using PostgreSQL is selected due to the structured and interconnected nature of the application's data (vacancies, skills, applications). PostgreSQL provides strong transactional integrity and powerful querying capabilities.For the MVP, uploaded documents (resumes, project descriptions) will be stored as bytea (BLOB) types directly within the database. This simplifies the architecture for a single-user system.

### [TRD-28] Data Models (Pydantic)
All data transferred between components (API, services, database) must be validated against these Pydantic models to ensure type safety and data integrity.

[TRD-29]
```python
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

# --- Base Models & Enums ---

class DocumentType(str, Enum):
    RESUME = "resume"
    PROJECT_DESCRIPTION = "project_description"
    OTHER = "other"

class VacancySource(str, Enum):
    LINKEDIN = "linkedin"
    INDEED = "indeed"

class ApplicationStatus(str, Enum):
    PENDING = "pending" # Vacancy saved, but no action taken
    SENT = "sent"
    CANCELED = "canceled"
    VIEWED = "viewed"

class GeneratedDocFormat(str, Enum):
    DOCX = "docx"
    MARKDOWN = "markdown"

# --- User Profile & Documents ---

class UserProfileBase(BaseModel):
    email: str
    # TODO: Add authentication fields post-MVP decision
    # password_hash: str 

class UserProfile(UserProfileBase):
    id: int
    created_at: datetime

class DocumentBase(BaseModel):
    file_name: str
    document_type: DocumentType
    content_hash: str # SHA256 hash to detect changes

class DocumentCreate(DocumentBase):
    file_content: bytes # The actual file content for creation

class Document(DocumentBase):
    id: int
    user_profile_id: int
    uploaded_at: datetime

# --- Skills ---

class SkillBase(BaseModel):
    name: str
    context: Optional[str] = None # Where the skill was found

class SkillCreate(SkillBase):
    pass

class Skill(SkillBase):
    id: int
    is_confirmed: bool = False
    source_document_id: int

# --- Vacancies ---

class VacancyBase(BaseModel):
    external_id: str = Field(..., description="Unique ID from the source platform")
    source: VacancySource
    title: str
    company_name: str
    location: str
    description_text: str
    url: str
    salary_range: Optional[str] = None
    job_level: Optional[str] = None
    visa_sponsorship_available: Optional[bool] = None

class VacancyCreate(VacancyBase):
    pass

class Vacancy(VacancyBase):
    id: int
    scraped_at: datetime
    match_score: Optional[float] = Field(None, ge=0, le=1) # Match score from 0 to 1

# --- Application Tracking & Generated Docs ---

class ApplicationBase(BaseModel):
    status: ApplicationStatus = ApplicationStatus.PENDING
    notes: Optional[str] = None

class ApplicationCreate(ApplicationBase):
    vacancy_id: int
    user_profile_id: int

class Application(ApplicationBase):
    id: int
    vacancy_id: int
    user_profile_id: int
    last_updated_at: datetime

class GeneratedDocumentBase(BaseModel):
    file_name: str
    doc_format: GeneratedDocFormat

class GeneratedDocumentCreate(GeneratedDocumentBase):
    file_content: bytes
    application_id: int

class GeneratedDocument(GeneratedDocumentBase):
    id: int
    application_id: int
    created_at: datetime

# --- System Logging ---

class LogLevel(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class ErrorLogBase(BaseModel):
    module_name: str
    level: LogLevel
    message: str
    traceback: Optional[str] = None

class ErrorLogCreate(ErrorLogBase):
    pass

class ErrorLog(ErrorLogBase):
    id: int
    timestamp: datetime
```

### [TRD-30] Entity Relationship Diagram (ERD)
[TRD-31]
```mermaid
erDiagram
    USER_PROFILE {
        int id PK
        varchar email UK
        timestamptz created_at
    }

    DOCUMENT {
        int id PK
        int user_profile_id FK
        varchar file_name
        varchar document_type
        varchar content_hash "SHA256 hash of file content"
        bytea file_content "BLOB storage for the document"
        timestamptz uploaded_at
    }

    SKILL {
        int id PK
        int source_document_id FK
        varchar name
        text context
        boolean is_confirmed
    }

    VACANCY {
        int id PK
        varchar external_id
        varchar source "e.g., LINKEDIN, INDEED"
        varchar title
        varchar company_name
        varchar location
        text description_text
        varchar url
        varchar salary_range
        varchar job_level
        boolean visa_sponsorship_available
        float match_score "Score from 0 to 1"
        timestamptz scraped_at
    }

    APPLICATION {
        int id PK
        int user_profile_id FK
        int vacancy_id FK
        varchar status "e.g., PENDING, SENT, CANCELED"
        text notes
        timestamptz last_updated_at
    }

    GENERATED_DOCUMENT {
        int id PK
        int application_id FK
        varchar file_name
        varchar doc_format "e.g., DOCX, MARKDOWN"
        bytea file_content
        timestamptz created_at
    }

    ERROR_LOG {
        int id PK
        varchar module_name
        varchar level "e.g., ERROR, CRITICAL"
        text message
        text traceback
        timestamptz timestamp
    }

    USER_PROFILE ||--o{ DOCUMENT : "uploads"
    DOCUMENT ||--o{ SKILL : "contains"
    USER_PROFILE ||--o{ APPLICATION : "creates"
    VACANCY ||--o{ APPLICATION : "is for"
    APPLICATION ||--o{ GENERATED_DOCUMENT : "has"
```

## [TRD-32] Component Blueprint & Class Diagram
This diagram outlines the key classes within each service and their relationships. It emphasizes a repository pattern for data access and interfaces for external services to promote testability and modularity.

[TRD-33]
```mermaid
classDiagram
    direction LR

    class NiceGUI_App {
        +build_ui()
    }

    class APIService {
        +FastAPI app
        +get_vacancies() List~Vacancy~
        +upload_document(file) Document
        +confirm_skills(skill_ids: List~int~)
        +generate_documents_for_vacancy(vacancy_id: int)
    }

    class TaskScheduler {
        +schedule_daily_scrape()
        +run_on_demand_scrape()
    }

    class ScraperService {
        -scrapers: Dict~VacancySource, IScraper~
        +scrape_all() List~Vacancy~
    }

    class IScraper {
        <<Interface>>
        +fetch() List~VacancyCreate~
    }
    IScraper <|.. LinkedInScraper
    IScraper <|.. IndeedScraper

    class NLPService {
        -llm_client: ILlmClient
        +extract_skills(doc_text: str) List~SkillCreate~
        +create_tailored_resume(resume_text: str, vacancy: Vacancy) str
        +create_cover_letter(resume_text: str, vacancy: Vacancy) str
    }
    
    class ILlmClient {
        <<Interface>>
        +invoke_prompt(prompt: str) str
    }
    ILlmClient <|.. OpenRouterClient

    class DocumentGenerationService {
        +create_docx(content: str) bytes
        +create_markdown(content: str) bytes
    }
    
    class NotificationService {
        -notifiers: List~INotifier~
        +send_summary(report: str)
    }

    class INotifier {
        <<Interface>>
        +send(message: str)
    }
    INotifier <|.. EmailNotifier
    INotifier <|.. TelegramNotifier

    class Repository {
        -db_session: Session
        +save_vacancy(vacancy: VacancyCreate) Vacancy
        +get_document(doc_id: int) Document
        +...
    }
    
    NiceGUI_App ..> APIService
    APIService *-- Repository
    APIService ..> NLPService
    APIService ..> DocumentGenerationService
    TaskScheduler ..> ScraperService
    TaskScheduler ..> NotificationService
    ScraperService *-- IScraper
    NLPService *-- ILlmClient
    NotificationService *-- INotifier
```

## [TRD-34] User Interface / User Experience Key Requirements
The UI will be built with NiceGUI, adhering to a minimalist, clean, and functional design optimized for desktop use.

### [TRD-35] General Look & Feel
[TRD-36] Style: Minimalist and clean. Ample white space, clear typography, and a focus on content. 

[TRD-37] Layout: A fixed sidebar for navigation and a main content area. Desktop-only; no mobile responsiveness is required for the MVP. 

[TRD-38] Interactivity: All interactive elements should provide immediate feedback (e.g., button press states, loading indicators for long-running tasks). 

### [TRD-39] Key Screens / Views
#### [TRD-40] Dashboard
[TRD-41] Purpose: Provide a high-level overview of the job application pipeline. 

[TRD-42] Components: 

[TRD-43] Key Metrics Display: Large number callouts for "Applications Sent," "Pending Review," "Canceled." 

[TRD-44] Application Status Chart: A pie chart visualizing the distribution of applications by status (ApplicationStatus). 

[TRD-45] Application Activity Chart: A line graph showing the number of applications sent over the last 30 days. 

[TRD-46] Quick Actions: Buttons to "Run New Vacancy Scan" (on-demand) and "View Latest Report". 

[TRD-47] Recent Activity Table: A small table showing the last 5 applications with their status and last update date. 

#### [TRD-48] Vacancies
[TRD-49] Purpose: Display, filter, and manage all scraped job vacancies. 

[TRD-50] Components: 

[TRD-51] Filter Bar: Dropdowns/inputs for filtering by VacancySource (LinkedIn, Indeed), Location, Visa Sponsorship, and a text search for titles/companies. 

[TRD-52] Vacancy Table: A table displaying a list of Vacancy objects. 

[TRD-53] Columns: Source, Job Title, Company, Location, Salary, Match Score, Scraped Date. 

[TRD-54] Row Actions: Each row will have buttons for "View Details," "Add to Favorites," and "Generate Documents." 

[TRD-55] Detail View: Clicking "View Details" will show a modal or side panel with the full description_text and a link to the original url. 

#### [TRD-56] Resume & Documents
[TRD-57] Purpose: Manage user's professional documents and the skills extracted from them. 

[TRD-58] Components: 

[TRD-59] Document Upload: A file upload component that accepts .docx and .pdf files. User can assign a DocumentType. 

[TRD-60] Document List: A table of all uploaded Document objects, showing file name, type, and upload date. Actions: "Re-analyze Skills," "Delete." 

[TRD-61] Skill Confirmation View: 

[TRD-62] When a document is analyzed, this view appears. It displays a list of extracted Skill objects. 

[TRD-63] Each skill is listed with a checkbox (is_confirmed toggle). The user can check/uncheck skills to approve them. 

[TRD-64] If a document with an identical content_hash is analyzed, the system will pre-populate the view with the previously confirmed skills. 

#### [TRD-65] Application Tracking
[TRD-66] Purpose: A detailed view of all tracked applications. 

[TRD-67] Components: 

[TRD-68] A comprehensive table listing all Application objects. 

[TRD-69] Columns: Company, Job Title, Status (ApplicationStatus dropdown to change status), Last Updated, Notes (editable text field). 

[TRD-70] Actions: A link to the associated Vacancy and a button to view/download GeneratedDocuments for that application. 

#### [TRD-71] Admin: Error Logs
[TRD-72] Purpose: A simple interface for the user to diagnose system issues. 

[TRD-73] Components: 

[TRD-74] Filter Controls: Dropdowns to filter logs by LogLevel (e.g., ERROR, CRITICAL) and module_name. A date range picker. 

[TRD-75] Log Table: Displays ErrorLog entries with columns for Timestamp, Module, Level, and Message. An expandable row to show the full traceback. 

## [TRD-76] Mathematical Specifications and Formulas
[TRD-77] API Performance: For user-facing API endpoints, the response time must meet the following criteria: $p_{95}(response\_time) &lt; 500ms$. This ensures a fluid user experience. 

[TRD-78] Match Score Calculation: The vacancy match score is not a simple mathematical formula but rather the output of an LLM. The requirement is that the NLP service must produce a normalized score. 

[TRD-79] $score = LLM\_evaluate(user\_skills, vacancy\_requirements)$ 

[TRD-80] The output must be constrained to the range $0 \leq score \leq 1$. 

[TRD-81] Content Hash: To detect if a document has changed, a SHA256 hash of the file's binary content will be calculated and stored. 

[TRD-82] $hash = SHA256(file\_content)$ 

## [TRD-83] DEVOPS Requirements
### [TRD-84] Deployment
[TRD-85] Containerization: The entire application (backend, UI, and dependencies) must be containerized using Docker. A docker-compose.yml file will be provided for easy local setup and execution. 

[TRD-86] Environment Configuration: All configurable parameters, including database connection strings, external API keys (LLM, Telegram), and notification settings, must be managed through an .env file. A .env.example file will be maintained in the repository. 

### [TRD-87] CI/CD Pipeline (GitHub Actions)
A GitHub Actions workflow will be created to automate testing and building. The pipeline will be triggered on every push to the 

main

 branch.

[TRD-88] Workflow Steps: 

[TRD-89] Checkout Code: Clones the repository. 

[TRD-90] Setup Python Environment: Installs Python and project dependencies. 

[TRD-91] Linting: Runs a static code analysis tool (e.g., flake8 or ruff) to enforce code quality. 

[TRD-92] Unit & Integration Testing: Executes the test suite using pytest. This step will require setting up a temporary PostgreSQL service within the CI environment. 

[TRD-93] Build Docker Image: Builds the Docker image for the application. 

[TRD-94] Push to Registry: Pushes the built image to a container registry (e.g., GitHub Container Registry). 

[TRD-95] Deployment Trigger: Manual deployment will be handled after the CI pipeline succeeds. For a personal project, this could be a docker-compose pull &amp;&amp; docker-compose up -d on the target machine. 

### [TRD-96] Monitoring & Logging
[TRD-97] Application Logging: The application will use Python's built-in logging module. Logs will be configured to output to standard output (for Docker to capture) and also written to the ERROR_LOG table in the PostgreSQL database for persistence and viewing in the admin UI. 

[TRD-98] Log Levels: Logs will be categorized by severity (INFO, WARNING, ERROR, CRITICAL) and by module_name to facilitate debugging. 

## [TRD-99] Implementation, Validation and Verification Strategy
### [TRD-100] Risk-First Implementation
The implementation will prioritize tackling the highest-risk components first to ensure project viability.

[TRD-101] External API Integration (Highest Risk): 

[TRD-102] Risk: External APIs (LinkedIn, Indeed, LLM) are subject to change, rate limiting, and anti-scraping measures. LLM prompts require significant tuning for accuracy. 

[TRD-103] De-risking Strategy: 

[TRD-104] Create standalone prototype scripts for scraping LinkedIn and Indeed to validate the approach before integrating into the main application. These will be abstracted behind an IScraper interface. 

[TRD-105] Develop an "NLP Sandbox" script to iteratively test and refine LLM prompts for skill extraction, resume tailoring, and cover letter generation. This logic will be abstracted behind the ILlmClient interface. 

[TRD-106] Document Parsing (Medium Risk): 

[TRD-107] Risk: Parsing .pdf and .docx files can be unreliable depending on the document's formatting. 

[TRD-108] De-risking Strategy: Use established Python libraries (python-docx, pypdf2) and create a dedicated module for text extraction. Test this module with a variety of real-world resume formats early in the development cycle. 

[TRD-109] Background Task Management (Low Risk): 

[TRD-110] Risk: Ensuring scheduled tasks run reliably and handle failures gracefully. 

[TRD-111] De-risking Strategy: Use the simple and well-documented schedule library for the MVP. Implement robust error handling and logging within each scheduled job. 

### [TRD-112] Validation and Verification Strategy
[TRD-113] Unit Testing: pytest will be used to write unit tests for all business logic in services and repositories. Tests will not have external dependencies (database, APIs will be mocked). Target code coverage: >80%. 

[TRD-114] Integration Testing: Integration tests will verify the interactions between components, such as API endpoints correctly calling services and services correctly interacting with the database. These tests will run against a dedicated test database spun up for the test run. External APIs (LLM, Scrapers) will be mocked to ensure tests are fast and reliable. 

[TRD-115] Manual Testing: As the primary user, the project owner will perform end-to-end manual testing of the user interface and core workflows during development. 

[TRD-116] Code Reviews: All code will be submitted via pull requests and must pass the CI pipeline before being considered for merging. 
