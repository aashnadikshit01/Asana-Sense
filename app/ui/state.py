"""UI state management."""
import uuid
from typing import Optional


class UIState:
    """State for a user session."""
    
    def __init__(self):
        self.user_id: str = str(uuid.uuid4())
        self.ws_connected: bool = False
        self.is_running: bool = False
        self.is_paused: bool = False  # Pause for review
        self.last_coach_out: Optional[dict] = None
        self.last_gemini: dict = {
            "cues": [],
            "ease": [],
            "challenge": [],
            "flow": []
        }
        self.favorites: list = []
        self.frame_id: int = 0
        self.pose_confirmed: bool = False
    
    def increment_frame_id(self) -> int:
        """Increment and return frame ID."""
        self.frame_id += 1
        return self.frame_id
