"""SQLAlchemy repository implementation."""
from typing import List, Tuple, Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base, Favorite, PersonalBest, PoseAttempt
from datetime import datetime


class SQLRepo:
    """SQLite-based repository implementation."""
    
    def __init__(self, db_path: str):
        self.engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def list_favorites(self, user_id: str) -> List[str]:
        """List user's favorite poses."""
        session = self.Session()
        try:
            favorites = session.query(Favorite).filter_by(user_id=user_id).all()
            return [fav.pose_name for fav in favorites]
        finally:
            session.close()
    
    def add_favorite(self, user_id: str, pose_name: str):
        """Add a favorite pose."""
        session = self.Session()
        try:
            # Check if already exists
            existing = session.query(Favorite).filter_by(
                user_id=user_id,
                pose_name=pose_name
            ).first()
            
            if not existing:
                favorite = Favorite(user_id=user_id, pose_name=pose_name)
                session.add(favorite)
                session.commit()
        finally:
            session.close()
    
    def remove_favorite(self, user_id: str, pose_name: str):
        """Remove a favorite pose."""
        session = self.Session()
        try:
            session.query(Favorite).filter_by(
                user_id=user_id,
                pose_name=pose_name
            ).delete()
            session.commit()
        finally:
            session.close()
    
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
        session = self.Session()
        try:
            pb = session.query(PersonalBest).filter_by(
                user_id=user_id,
                pose_name=pose_name
            ).first()
            
            if pb is None:
                # First attempt
                new_pb = PersonalBest(
                    user_id=user_id,
                    pose_name=pose_name,
                    best_score=score
                )
                session.add(new_pb)
                session.commit()
                return (True, None)
            
            prev_best = pb.best_score
            if score > prev_best:
                pb.best_score = score
                pb.updated_at = datetime.utcnow()
                session.commit()
                return (True, prev_best)
            
            return (False, prev_best)
        finally:
            session.close()
    
    def log_attempt(
        self,
        user_id: str,
        pose_name: str,
        score: float,
        subscores: dict,
        issues_top: list
    ):
        """Log a pose attempt."""
        session = self.Session()
        try:
            attempt = PoseAttempt(
                user_id=user_id,
                pose_name=pose_name,
                score=score,
                subscores_json=subscores,
                issues_json=issues_top
            )
            session.add(attempt)
            session.commit()
        finally:
            session.close()
