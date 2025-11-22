from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Nylas Configuration
    NYLAS_API_KEY: str
    NYLAS_API_URI: str = "https://api.us.nylas.com"
    NYLAS_GRANT_ID: str
    NYLAS_CLIENT_SECRET: str
    
    # Database
    DATABASE_URL: str = "sqlite:///./email_service.db"
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
