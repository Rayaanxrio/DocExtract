from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "DocExtract"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./docextract.db"
    
    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: list = ["pdf", "jpg", "jpeg", "png"]
    
    # OCR Settings
    # Windows default path - update in .env if different
    TESSERACT_CMD: Optional[str] = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    OCR_LANGUAGE: str = "eng"
    PDF_DPI: int = 300
    
    # LLM Settings - Default to HuggingFace for easier setup
    LLM_PROVIDER: str = "huggingface"  # "ollama" or "huggingface"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"
    HUGGINGFACE_MODEL: str = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    LLM_TIMEOUT: int = 300  # Increased for HuggingFace model loading
    LLM_MAX_TOKENS: int = 2048
    
    # Processing
    BATCH_SIZE: int = 5
    CONFIDENCE_THRESHOLD: float = 70.0
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
