"""Database connection and session management."""
from sqlmodel import create_engine, Session, SQLModel
from app.config import settings


# Create engine with Neon PostgreSQL connection
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.ENVIRONMENT == "development",
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Verify connections before using them
)


def get_session():
    """
    Dependency for database sessions.

    Yields a SQLModel session that automatically commits and closes.
    Used as a FastAPI dependency.
    """
    with Session(engine) as session:
        yield session


def init_db():
    """
    Initialize database tables.

    Creates all tables defined in SQLModel models.
    Should only be used in development or testing.
    In production, use Alembic migrations.
    """
    SQLModel.metadata.create_all(engine)
