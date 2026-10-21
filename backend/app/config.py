import os
from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

class Settings(BaseSettings):
    APP_NAME: str = "VISION"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Security
    VISION_SECRET_KEY: str = "7j8k9l0m1n2o3p4q5r6s7t8u9v0w1x2y3z4a5b6c7d8="  # Base64 Fernet 32-byte key
    ALLOWED_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"]
    
    # Paths
    BASE_DIR: Path = BASE_DIR
    DATA_DIR: Path = DATA_DIR
    DATABASE_PATH: Path = DATA_DIR / "vision.db"
    CHROMA_PERSIST_DIR: Path = DATA_DIR / "chroma"
    WORKSPACES_DIR: Path = DATA_DIR / "workspaces"
    DEMO_DIR: Path = BASE_DIR.parent / "demo_projects"
    
    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    DEFAULT_OLLAMA_MODEL: str = "qwen2.5-coder:1.5b"
    
    # Debugging Pipeline Limits
    MAX_PATCH_ATTEMPTS: int = 3
    SANDBOX_TEST_TIMEOUT_SECONDS: int = 45
    MAX_UPLOAD_SIZE_MB: int = 50
    MAX_FILE_COUNT: int = 500
    
    # Multi-AI Limits
    MAX_AGENTS_PER_WORKFLOW: int = 8
    MAX_PARALLEL_REQUESTS: int = 4
    AGENT_TIMEOUT_SECONDS: int = 60

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }

settings = Settings()

# Ensure directories exist
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
settings.WORKSPACES_DIR.mkdir(parents=True, exist_ok=True)
