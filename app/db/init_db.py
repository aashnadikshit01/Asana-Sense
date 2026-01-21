"""Database initialization."""
from .memory_repo import MemoryRepo
from .repo import SQLRepo
from ..config import config


def get_repo():
    """
    Get repository instance based on config.
    
    Returns:
        Repository instance (SQLRepo or MemoryRepo)
    """
    if config.DB_ENABLED:
        try:
            return SQLRepo(config.SQLITE_PATH)
        except Exception as e:
            print(f"Warning: Failed to initialize SQLite repo: {e}")
            print("Falling back to in-memory repo")
            return MemoryRepo()
    else:
        return MemoryRepo()


# Global repo instance
repo = get_repo()
