"""
Configuration settings for the application.
"""

from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings."""
    
    # Environment
    ENVIRONMENT: str = Field(default="development", description="Environment: development, staging, production")
    
    # CORS settings
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://127.0.0.1:3000"],
        description="Allowed CORS origins"
    )
    
    # Security
    ALLOWED_HOSTS: List[str] = Field(
        default=["localhost", "127.0.0.1"],
        description="Allowed hosts for production"
    )
    
    # Rate limiting
    RATE_LIMIT_REQUESTS: str = Field(
        default="100/minute",
        description="Rate limit for API requests"
    )
    
    # PDF Generation settings
    MAX_CODE_SIZE_MB: int = Field(
        default=10,
        description="Maximum size of code input in MB"
    )
    
    PDF_FONT_SIZE: int = Field(
        default=10,
        description="Font size for code in PDF"
    )
    
    PDF_MARGIN_INCHES: float = Field(
        default=0.75,
        description="PDF margin in inches"
    )
    
    # Security settings
    SECRET_KEY: str = Field(
        default="your-secret-key-change-in-production",
        description="Secret key for JWT tokens"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()