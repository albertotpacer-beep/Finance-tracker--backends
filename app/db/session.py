# Creates the SQLAlchemy database engine.
from sqlalchemy import create_engine
# Creates reusable database session factories.
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings

# Enable connection health checks when checking out pooled connections.
engine = create_engine(get_settings().database_url, pool_pre_ping=True)
# Create sessions without flushing pending changes before every query.
SessionLocal = sessionmaker(bind=engine, autoflush=False)


def get_db():
    # Create one database session for the request.
    db = SessionLocal()
    try:
        # Yield the session for FastAPI dependency injection.
        yield db
    finally:
        # Always release the session, including when a request fails.
        db.close()