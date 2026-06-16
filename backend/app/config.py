import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "MedGPT AI"
    DATABASE_URL: str = "sqlite+aiosqlite:///./medgpt.db"
    SECRET_KEY: str = "supersecretjwtkeyforauth123!@#"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 1 day
    
    # AI APIs
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    
    # Default Admin Seed
    ADMIN_EMAIL: str = "admin@medgpt.ai"
    ADMIN_PASSWORD: str = "AdminMedGPT2026!"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
