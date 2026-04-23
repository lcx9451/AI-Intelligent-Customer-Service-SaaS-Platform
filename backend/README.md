# AI Customer Service Backend

> Python FastAPI + PostgreSQL + Redis + Kafka

## Quick Start

```bash
# 1. Install Poetry
pip install poetry

# 2. Install dependencies
poetry install

# 3. Configure environment
cp .env.example .env

# 4. Run database migrations
poetry run alembic upgrade head

# 5. Start dev server
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 6. Run tests
poetry run pytest

# 7. Run with coverage
poetry run pytest --cov=app --cov-report=html --cov-report=term-missing
```

## Environment Variables

See `.env.example` for all required variables.

## Project Structure

```
backend/
├── app/
│   ├── api/v1/          # API routes (auth, sessions, tickets)
│   ├── core/            # config, errors, security
│   ├── db/              # SQLAlchemy + Redis connections
│   ├── middleware/      # JWT auth dependency
│   ├── models/          # SQLAlchemy ORM models
│   ├── schemas/         # Pydantic request/response schemas
│   ├── services/        # Business logic layer
│   ├── workers/         # Kafka producer/consumer
│   └── main.py          # FastAPI entry point
├── alembic/             # Database migrations
├── tests/               # Pytest test suite
├── scripts/             # curl tests + Postman collection
├── pyproject.toml       # Poetry dependencies
└── README.md
```

## ER Diagram

```
┌────────────────────┐          ┌────────────────────┐
│       users        │          │     sessions       │
├────────────────────┤          ├────────────────────┤
│ id (UUID, PK)      │          │ id (UUID, PK)      │
│ email (VARCHAR)    │          │ customer_id        │
│ hashed_password    │          │ status (ENUM)      │
│ full_name          │          │ language           │
│ role (ENUM)        │          │ channel (ENUM)     │
│ is_active (BOOL)   │          │ ai_confidence      │
│ tenant_id (UUID)   │          │ sentiment          │
│ ...audit fields    │          │ ...audit fields    │
└─────────┬──────────┘          └─────────┬──────────┘
          │                               │
          │                     ┌─────────┴──────────┐
          │                     │     messages       │
          │                     ├────────────────────┤
          │                     │ id (UUID, PK)      │
          │                     │ session_id (FK)    │
          │                     │ sender_type        │
          │                     │ content (TEXT)     │
          │                     │ ...audit fields    │
          │                     └────────────────────┘
          │
          │                     ┌────────────────────┐
          │                     │     tickets        │
          │                     ├────────────────────┤
          │                     │ id (UUID, PK)      │
          └─────────────────────│ customer_id        │
                                │ ticket_number      │
                                │ session_id (FK)    │
                                │ title              │
                                │ description        │
                                │ category (ENUM)    │
                                │ priority (ENUM)    │
                                │ status (ENUM)      │
                                │ assigned_to        │
                                │ sla_deadline       │
                                │ ...audit fields    │
                                └────────────────────┘

Indexes:
- users: email (unique), tenant_id, role
- sessions: customer_id, status, created_at DESC, tenant_id
- messages: session_id, created_at DESC
- tickets: ticket_number (unique), customer_id, status+priority, sla_deadline, tenant_id
```

## Coding Standards

- **Python**: PEP 8 + Google style docstrings
- **Formatting**: Black (line-length 100)
- **Import sorting**: isort (profile=black)
- **Linting**: flake8
- **Type hints**: Full type annotation (mypy compatible)
- **Commits**: Conventional Commits format
