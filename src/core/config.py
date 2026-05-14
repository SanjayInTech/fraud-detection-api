from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )
    
    app_name: str = "Fraud Detection API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    database_url: str = "sqlite:///./fraud_detection.db"
    
    secret_key: str = "default-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    rate_limit_per_minute: int = 60
    
    model_path: str = "ml_pipeline/models/model_hybrid.pkl"
    model_version: str = "1.0.0"
    
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    cors_origins: str = '["http://localhost:3000"]'


@lru_cache()
def get_settings() -> Settings:
    return Settings()
