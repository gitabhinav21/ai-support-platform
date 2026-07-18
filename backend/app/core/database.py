from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.models import Base

# Create database engine
engine = create_engine(
    settings.database_url,
    echo=settings.debug  # logs all SQL queries when debug=True
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def create_tables():
    """Create all tables in database"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """
    Dependency function — gives each request its own database session
    Automatically closes session when request is done
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()