"""Simple TTL cache for Gemini responses."""
import time
from typing import Optional, Tuple
from ..config import config


class GeminiCache:
    """TTL cache for Gemini responses."""
    
    def __init__(self):
        self.cache = {}  # key -> (response, timestamp)
    
    def _make_key(self, pose_name: str, score: float, issue_ids: Tuple[str, ...]) -> str:
        """Create cache key."""
        score_bucket = int(score // 5) * 5  # Round to nearest 5
        return f"{pose_name}:{score_bucket}:{hash(issue_ids)}"
    
    def get(self, pose_name: str, score: float, issue_ids: list) -> Optional[dict]:
        """
        Get cached response if valid.
        
        Args:
            pose_name: Pose name
            score: Current score
            issue_ids: List of issue IDs
        
        Returns:
            Cached response or None
        """
        key = self._make_key(pose_name, score, tuple(sorted(issue_ids)))
        
        if key in self.cache:
            response, timestamp = self.cache[key]
            age = time.time() - timestamp
            
            if age < config.GEMINI_CACHE_TTL_SEC:
                return response
            else:
                # Expired, remove
                del self.cache[key]
        
        return None
    
    def set(self, pose_name: str, score: float, issue_ids: list, response: dict):
        """
        Cache a response.
        
        Args:
            pose_name: Pose name
            score: Current score
            issue_ids: List of issue IDs
            response: Gemini response to cache
        """
        key = self._make_key(pose_name, score, tuple(sorted(issue_ids)))
        self.cache[key] = (response, time.time())
    
    def clear(self):
        """Clear all cached entries."""
        self.cache.clear()


# Global cache instance
gemini_cache = GeminiCache()
