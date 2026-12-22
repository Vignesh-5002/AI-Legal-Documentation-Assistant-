import os
import secrets
from typing import Optional
from dotenv import load_dotenv

# Load local backend/.env if present regardless of working directory
_BACKEND_ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(dotenv_path=_BACKEND_ENV_PATH)
load_dotenv()

class ConfigMeta(type):
    """Metaclass implementing the thread-safe Singleton Pattern for App Configuration."""
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(ConfigMeta, cls).__call__(*args, **kwargs)
        return cls._instances[cls]

class Settings(metaclass=ConfigMeta):
    """
    Singleton Configuration Manager.
    Centralized configuration point across backend modules.
    """
    def __init__(self):
        self.APP_NAME: str = "AI-Powered Legal Documentation Assistant"
        self.APP_VERSION: str = "1.0.0"
        self.DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
        
        # PostgreSQL Configuration
        self.POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
        self.POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "")
        self.POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
        self.POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5432")
        self.POSTGRES_DB: str = os.getenv("POSTGRES_DB", "ai_legal_db")
        
        # LLM Configurations
        self.GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")
        self.OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY", "")
        self.ACTIVE_STRATEGY: str = os.getenv("ACTIVE_STRATEGY", "deterministic") # "gemini", "openai", or "deterministic"
        self.GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
        self.OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

        # JWT Security
        self.JWT_SECRET: str = os.getenv("JWT_SECRET") or secrets.token_urlsafe(32)
        self.JWT_ALGORITHM: str = "HS256"
        self.JWT_EXPIRE_MINUTES: int = 60 * 24 # 24 hours

    @property
    def postgres_connection_url(self) -> str:
        """Returns standard PostgreSQL connection string."""
        pwd_part = f":{self.POSTGRES_PASSWORD}" if self.POSTGRES_PASSWORD else ""
        return f"postgresql+psycopg2://{self.POSTGRES_USER}{pwd_part}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def fallback_sqlite_url(self) -> str:
        """Fallback local SQLite database path if PostgreSQL credentials are not yet entered."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return f"sqlite:///{os.path.join(base_dir, 'legal_assistant_fallback.db')}"

    def update_credentials(self, postgres_password: Optional[str] = None, gemini_key: Optional[str] = None, openai_key: Optional[str] = None, strategy: Optional[str] = None):
        """Allows dynamic runtime updates to credentials from the UI or API."""
        if postgres_password is not None:
            self.POSTGRES_PASSWORD = postgres_password
        if gemini_key is not None:
            self.GEMINI_API_KEY = gemini_key
            if gemini_key.strip():
                self.ACTIVE_STRATEGY = "gemini"
        if openai_key is not None:
            self.OPENAI_API_KEY = openai_key
            if openai_key.strip():
                self.ACTIVE_STRATEGY = "openai"
        if strategy is not None:
            self.ACTIVE_STRATEGY = strategy

# Export singleton instance
settings = Settings()
