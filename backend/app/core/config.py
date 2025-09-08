from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    MONGODB_URL: str
    DATABASE_NAME: str = "url_shortener"
    
    # JWT
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Application
    ENVIRONMENT: str = "development"
    BASE_URL: str = "http://localhost:3000"
    SHORT_URL_LENGTH: int = 8
    
    class Config:
        env_file = ".env"


settings = Settings()