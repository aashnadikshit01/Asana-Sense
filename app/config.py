"""Application configuration."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration."""
    
    # Gemini / LLM settings
    GEMINI_ENABLED: bool = os.getenv("GEMINI_ENABLED", "1") == "1"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    GEMINI_MIN_INTERVAL_SEC: float = 1.5
    GEMINI_CACHE_TTL_SEC: int = 45
    
    # Vision/processing settings
    TARGET_FPS: int = 6
    FRAME_WIDTH: int = 640
    VISIBILITY_MIN: float = 0.55
    
    # Database settings
    DB_ENABLED: bool = os.getenv("DB_ENABLED", "1") == "1"
    SQLITE_PATH: str = os.getenv("SQLITE_PATH", "./yoga_coach.sqlite")
    
    # Analysis settings
    ISSUE_TOP_K: int = 3
    FLOW_MIN_LEN: int = 4
    FLOW_MAX_LEN: int = 8


# Global config instance
config = Config()
