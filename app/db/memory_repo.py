"""In-memory repository implementation."""
from typing import List, Tuple, Optional
from datetime import datetime


class MemoryRepo:
    """In-memory implementation of repository interface."""
    
    def __init__(self):
        self.favorites = {}  # user_id -> set of pose_names
        self.personal_bests = {}  # (user_id, pose_name) -> best_score
        self.attempts = []  # List of attempt dicts
    
    def list_favorites(self, user_id: str) -> List[str]:
        """List user's favorite poses."""
        return list(self.favorites.get(user_id, set()))
    
    def add_favorite(self, user_id: str, pose_name: str):
        """Add a favorite pose."""
        if user_id not in self.favorites:
            self.favorites[user_id] = set()
        self.favorites[user_id].add(pose_name)
    
    def remove_favorite(self, user_id: str, pose_name: str):
        """Remove a favorite pose."""
        if user_id in self.favorites:
            self.favorites[user_id].discard(pose_name)
    
    def update_best_if_improved(
        self,
        user_id: str,
        pose_name: str,
        score: float
    ) -> Tuple[bool, Optional[float]]:
        """
        Update personal best if score improved.
        
        Returns:
            (is_pb, prev_best) tuple
        """
        key = (user_id, pose_name)
        prev_best = self.personal_bests.get(key)
        
        if prev_best is None or score > prev_best:
            self.personal_bests[key] = score
            return (True, prev_best)
        
        return (False, prev_best)
    
    def log_attempt(
        self,
        user_id: str,
        pose_name: str,
        score: float,
        subscores: dict,
        issues_top: list
    ):
        """Log a pose attempt."""
        self.attempts.append({
            "user_id": user_id,
            "pose_name": pose_name,
            "score": score,
            "timestamp": datetime.utcnow(),
            "subscores": subscores,
            "issues": issues_top
        })
