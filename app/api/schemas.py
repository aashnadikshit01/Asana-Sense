"""WebSocket protocol schemas for UI ↔ Server communication."""
from pydantic import BaseModel
import base64


class FrameIn(BaseModel):
    """Frame sent from UI to server."""
    frame_id: int
    user_id: str
    mode: str  # "auto" or "target"
    target_pose: str | None = None
    jpeg_b64: str  # base64 encoded JPEG


class CoachOut(BaseModel):
    """Coaching response sent from server to UI."""
    frame_id: int
    pose_name: str
    confidence: float
    score: float
    subscores: dict[str, float]
    top_issues: list[dict]  # {id, severity, evidence, joints}
    cues: list[dict]  # {title, steps, why}
    ease: list[str]  # 3 items
    challenge: list[str]  # 3 items
    flow: list[dict]  # {pose, hold}
    annotated_jpeg_b64: str
    personal_best: bool
    prev_best: float | None
    camera_tips: list[str]  # only if pose unknown / low confidence


# Helper functions
def bytes_to_b64(data: bytes) -> str:
    """Convert bytes to base64 string."""
    return base64.b64encode(data).decode('utf-8')


def b64_to_bytes(b64_str: str) -> bytes:
    """Convert base64 string to bytes."""
    return base64.b64decode(b64_str)
