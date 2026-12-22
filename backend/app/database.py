import json
import logging
from datetime import datetime, timezone
from typing import Generator
from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Boolean
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship, Session
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from app.config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()

def utc_now():
    return datetime.now(timezone.utc)

# ----------------- Database Models -----------------

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="user") # "user" or "admin"
    created_at = Column(DateTime, default=utc_now)

    documents = relationship("Document", back_populates="owner", cascade="all, delete-orphan")

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    document_type = Column(String(100), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    status = Column(String(50), default="draft") # draft, reviewed, finalized
    input_data_json = Column(Text, default="{}")
    current_content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    owner = relationship("User", back_populates="documents")
    versions = relationship("DocumentVersion", back_populates="document", cascade="all, delete-orphan")
    reviews = relationship("ReviewAudit", back_populates="document", cascade="all, delete-orphan")
    observer_logs = relationship("ObserverLog", back_populates="document", cascade="all, delete-orphan")

class DocumentVersion(Base):
    __tablename__ = "document_versions"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    change_summary = Column(String(255), default="Document generation/edit")
    created_at = Column(DateTime, default=utc_now)

    document = relationship("Document", back_populates="versions")

class ReviewAudit(Base):
    __tablename__ = "review_audits"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    score = Column(Integer, default=85) # 0-100
    issues_json = Column(Text, default="[]")
    suggestions_json = Column(Text, default="[]")
    missing_clauses_json = Column(Text, default="[]")
    reflection_notes = Column(Text, default="")
    created_at = Column(DateTime, default=utc_now)

    document = relationship("Document", back_populates="reviews")

class ObserverLog(Base):
    __tablename__ = "observer_logs"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)
    event_type = Column(String(100), nullable=False) # e.g. "DOCUMENT_CREATED", "DOCUMENT_UPDATED", "DOCUMENT_EXPORTED"
    observer_name = Column(String(100), nullable=False) # e.g. "StorageObserver", "HistoryObserver", "AuditObserver"
    payload_json = Column(Text, default="{}")
    timestamp = Column(DateTime, default=utc_now)

    document = relationship("Document", back_populates="observer_logs")

class LegalKnowledge(Base):
    __tablename__ = "legal_knowledge"
    id = Column(String(50), primary_key=True)
    act = Column(String(255), nullable=False)
    section = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    document_type = Column(String(100), default="All")
    clause_category = Column(String(100), nullable=False)
    text = Column(Text, nullable=False)
    practical_application = Column(Text, default="")
    created_at = Column(DateTime, default=utc_now)


# ----------------- Database Manager (Singleton) -----------------

class DatabaseManagerMeta(type):
    """Metaclass ensuring DatabaseManager is a Singleton."""
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(DatabaseManagerMeta, cls).__call__(*args, **kwargs)
        return cls._instances[cls]

class DatabaseManager(metaclass=DatabaseManagerMeta):
    """
    Singleton Database Manager:
    - Automatically manages connection to PostgreSQL (or graceful SQLite fallback)
    - Initializes schemas and tables
    - Provides DB sessions
    """
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self.is_postgres = False
        self.connection_status = "uninitialized"
        self.error_message = ""
        self.init_database()

    def _ensure_postgres_database_exists(self) -> bool:
        """Attempts to connect to default postgres database and CREATE DATABASE if needed."""
        try:
            conn = psycopg2.connect(
                dbname="postgres",
                user=settings.POSTGRES_USER,
                password=settings.POSTGRES_PASSWORD,
                host=settings.POSTGRES_HOST,
                port=settings.POSTGRES_PORT,
                connect_timeout=3
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cur = conn.cursor()
            cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{settings.POSTGRES_DB}';")
            exists = cur.fetchone()
            if not exists:
                cur.execute(f'CREATE DATABASE "{settings.POSTGRES_DB}";')
                logger.info(f"Database {settings.POSTGRES_DB} created successfully.")
            cur.close()
            conn.close()
            return True
        except Exception as e:
            logger.warning(f"Could not automatically create/verify database {settings.POSTGRES_DB}: {e}")
            self.error_message = str(e)
            return False

    def init_database(self):
        """Initializes database engine and creates all tables."""
        # Try PostgreSQL first
        if settings.POSTGRES_PASSWORD:
            pg_available = self._ensure_postgres_database_exists()
            if pg_available:
                try:
                    self.engine = create_engine(settings.postgres_connection_url, echo=False, pool_pre_ping=True)
                    Base.metadata.create_all(bind=self.engine)
                    self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
                    self.is_postgres = True
                    self.connection_status = "Connected to PostgreSQL"
                    self.error_message = ""
                    logger.info("Successfully connected to PostgreSQL database!")
                    return
                except Exception as e:
                    self.error_message = f"PostgreSQL connection error: {e}"
                    logger.error(self.error_message)

        # Fallback to local SQLite if PostgreSQL credentials not supplied or failed
        logger.info("Using SQLite fallback storage for seamless immediate access.")
        self.engine = create_engine(settings.fallback_sqlite_url, connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.is_postgres = False
        self.connection_status = "Using Local SQLite (Awaiting PostgreSQL password in Settings)"

    def reconnect(self):
        """Re-triggers connection attempt, e.g. after user enters password in settings."""
        self.init_database()
        return {
            "is_postgres": self.is_postgres,
            "status": self.connection_status,
            "error": self.error_message
        }

    def get_session(self) -> Session:
        return self.SessionLocal()

# Global Singleton instance
db_manager = DatabaseManager()

def get_db() -> Generator[Session, None, None]:
    """Dependency for FastAPI endpoints."""
    db = db_manager.get_session()
    try:
        yield db
    finally:
        db.close()
