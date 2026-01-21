"""SQLAlchemy models."""
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Favorite(Base):
    """Favorite poses."""
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, nullable=False)
    pose_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint('user_id', 'pose_name', name='uq_user_pose'),
    )


class PersonalBest(Base):
    """Personal best scores for poses."""
    __tablename__ = "personal_bests"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, nullable=False)
    pose_name = Column(String, nullable=False)
    best_score = Column(Float, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint('user_id', 'pose_name', name='uq_user_pose_pb'),
    )


class PoseAttempt(Base):
    """Log of pose attempts."""
    __tablename__ = "pose_attempts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, nullable=False)
    pose_name = Column(String, nullable=False)
    score = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    subscores_json = Column(JSON)
    issues_json = Column(JSON)
