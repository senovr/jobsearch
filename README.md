# Job Search Assistant

A personalized job application assistant that streamlines the job search process by automating the discovery of relevant job openings and tailoring application materials to match each opportunity.

## Features

- **Vacancy Sourcing**: Automatically scrapes job postings from LinkedIn and Indeed
- **Document Management**: Upload and analyze resumes and project descriptions
- **Skills Extraction**: AI-powered skill extraction with user confirmation
- **Smart Matching**: Compare your profile against job requirements with match scoring
- **Document Generation**: Automatically generate tailored resumes and cover letters
- **Application Tracking**: Track application statuses and progress
- **Notifications**: Email and Telegram notifications for job opportunities
- **Scheduling**: On-demand and scheduled job scraping

## Technology Stack

- **Backend**: Python with FastAPI
- **Frontend**: NiceGUI for desktop interface
- **Database**: PostgreSQL
- **AI/ML**: OpenAI/OpenRouter compatible LLM integration
- **Deployment**: Docker with GitHub Actions CI/CD

## Quick Start

### Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Docker (optional)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd jobsearch
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Set up the database:
```bash
# Create PostgreSQL database
createdb jobsearch_db

# Run migrations (when available)
alembic upgrade head
```

6. Run the application:
```bash
python main.py
```

### Docker Setup

1. Build and run with Docker Compose:
```bash
docker-compose up --build
```

## Configuration

Copy `.env.example` to `.env` and configure the following:

- **Database**: PostgreSQL connection string
- **LLM**: OpenAI or OpenRouter API key
- **Notifications**: Email SMTP settings and Telegram bot token
- **Scraping**: Rate limiting and source configuration

## Project Structure

```
jobsearch/
├── src/
│   ├── api/              # FastAPI routes and endpoints
│   ├── core/             # Configuration and settings
│   ├── db/               # Database session and repository
│   ├── models/           # Pydantic and SQLAlchemy models
│   ├── services/         # Business logic services
│   └── ui/               # NiceGUI interface components
├── tests/                # Test files
├── .github/workflows/    # CI/CD pipeline
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
└── README.md            # This file
```

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black src/
flake8 src/
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

## License

This project is for personal use. Please respect the terms of service of external APIs (LinkedIn, Indeed, OpenAI/OpenRouter).

## Contributing

This is a personal project. For issues or suggestions, please create an issue in the repository.
