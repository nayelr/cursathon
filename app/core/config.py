"""
Application configuration using Pydantic settings
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # Application
    ENVIRONMENT: str = "development"
    API_BASE_URL: str = "http://localhost:8000"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/concierge_db"
    DATABASE_URL_SYNC: str = "postgresql://user:password@localhost:5432/concierge_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # AI Services
    MINIMAX_API_KEY: Optional[str] = None
    MINIMAX_GROUP_ID: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    DEFAULT_LLM_PROVIDER: str = "minimax"
    
    # Voice Services (ElevenLabs)
    ELEVENLABS_API_KEY: Optional[str] = None
    ELEVENLABS_VOICE_ID: str = "21m00Tcm4TlvDq8ikWAM"  # Rachel voice
    ELEVENLABS_MODEL_ID: str = "eleven_monolingual_v1"
    ENABLE_VOICE: bool = True
    VOICE_LANGUAGE: str = "en-US"
    
    # Calendar Integration
    GOOGLE_CALENDAR_CREDENTIALS_PATH: str = "./service-account.json"
    # OAuth alternative (if not using service account)
    GOOGLE_CALENDAR_CLIENT_ID: Optional[str] = None
    GOOGLE_CALENDAR_CLIENT_SECRET: Optional[str] = None
    USE_OAUTH_CALENDAR: bool = False
    DEFAULT_CALENDAR_ID: str = "primary"
    CALENDAR_TIMEZONE: str = "America/New_York"
    
    # Restaurant APIs
    YELP_API_KEY: Optional[str] = None
    GOOGLE_PLACES_API_KEY: Optional[str] = None
    OPENTABLE_API_KEY: Optional[str] = None
    
    # Communication
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None
    
    # Authentication
    JWT_SECRET_KEY: str = "your-super-secret-key-change-this"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Vector Database (optional)
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_ENVIRONMENT: Optional[str] = None
    PINECONE_INDEX_NAME: str = "restaurants"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Mock Mode
    MOCK_RESTAURANT_API: bool = False
    MOCK_BOOKING_API: bool = True
    MOCK_CALENDAR_API: bool = False
    MOCK_VOICE_API: bool = False
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173,http://localhost:8080"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()
