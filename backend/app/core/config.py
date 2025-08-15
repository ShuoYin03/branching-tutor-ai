from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # App settings
    APP_NAME: str = "Branching Tutor AI"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    PORT: int = 8000
    
    # Database settings
    DATABASE_URL: str = "postgresql://admin:password@localhost:5432/branching_tutor_ai"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "branching_tutor_ai"
    DB_USER: str = "admin"
    DB_PASSWORD: str = "password"
    
    # Redis settings
    REDIS_URL: str = "redis://localhost:6379"
    
    # Elasticsearch settings
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    
    # Authentication
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    
    # OpenAI settings
    OPENAI_API_KEY: str = ""
    
    # CORS settings
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Build DATABASE_URL from components if not provided
        if not self.DATABASE_URL:
            self.DATABASE_URL = f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

settings = Settings()
