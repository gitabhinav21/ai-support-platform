from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App Settings
    app_name: str = "AI Support Platform"
    app_version: str = "1.0.0"
    debug: bool = True
    secret_key: str = "default-secret-key-change-in-production"

    # Database
    database_url: str = "postgresql://postgres:password@localhost:5432/ai_support_db"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Anthropic (optional - not using now)
    anthropic_api_key: Optional[str] = None

    # Groq (Free AI API)
    groq_api_key: Optional[str] = None
    groq_model: str = "llama3-70b-8192"

    # Qdrant
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333

    # SendGrid
    sendgrid_api_key: Optional[str] = None
    from_email: Optional[str] = None

    # JWT
    jwt_secret_key: str = "default-jwt-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = False


# Single instance used everywhere in the app
settings = Settings()