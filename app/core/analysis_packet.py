"""Create compact analysis packet for Gemini."""
from typing import Dict, List
from .features import Features
from ..config import config


def make_analysis_packet(
    user_id: str,
    pose_name: str,
    confidence: float,
    score: float,
    subscores: Dict[str, float],
    features: Features,
    issues_top: List[dict],
    camera_quality: Dict
) -> dict:
    """
    Create compact analysis packet for LLM.
    
    Args:
        user_id: User identifier
        pose_name: Detected pose name
        confidence: Classification confidence
        score: Total score
        subscores: Score breakdown
        features: Computed features
        issues_top: Top issues
        camera_quality: Camera quality metrics
    
    Returns:
        Compact analysis dict
    """
    # Extract only relevant angles (ones mentioned in issues or key pose angles)
    relevant_angles = {}
    issue_ids = [issue["id"] for issue in issues_top]
    
    # Always include key angles for the pose
    if pose_name in ["Downward Dog", "Plank"]:
        relevant_angles["left_elbow"] = features.angles_deg.get("left_elbow", 0)
        relevant_angles["right_elbow"] = features.angles_deg.get("right_elbow", 0)
        relevant_angles["left_knee"] = features.angles_deg.get("left_knee", 0)
        relevant_angles["right_knee"] = features.angles_deg.get("right_knee", 0)
    elif pose_name == "Warrior II":
        relevant_angles["left_knee"] = features.angles_deg.get("left_knee", 0)
        relevant_angles["right_knee"] = features.angles_deg.get("right_knee", 0)
        relevant_angles["left_shoulder"] = features.angles_deg.get("left_shoulder", 0)
        relevant_angles["right_shoulder"] = features.angles_deg.get("right_shoulder", 0)
    elif pose_name == "Chair":
        relevant_angles["left_knee"] = features.angles_deg.get("left_knee", 0)
        relevant_angles["right_knee"] = features.angles_deg.get("right_knee", 0)
        relevant_angles["left_hip"] = features.angles_deg.get("left_hip", 0)
        relevant_angles["right_hip"] = features.angles_deg.get("right_hip", 0)
    elif pose_name == "Tree":
        relevant_angles["left_knee"] = features.angles_deg.get("left_knee", 0)
        relevant_angles["right_knee"] = features.angles_deg.get("right_knee", 0)
    else:
        # Include main angles
        relevant_angles = dict(list(features.angles_deg.items())[:4])
    
    # Build compact packet
    packet = {
        "pose": {
            "name": pose_name,
            "confidence": round(confidence, 2)
        },
        "score": round(score, 1),
        "subscores": {k: round(v, 1) for k, v in subscores.items()},
        "angles_deg": {k: round(v, 1) for k, v in relevant_angles.items()},
        "checks": [
            {
                "id": issue["id"],
                "severity": round(issue["severity"], 2),
                "evidence": issue["evidence"]
            }
            for issue in issues_top
        ],
        "camera_quality": camera_quality,
        "constraints": {
            "max_cues": 3,
            "flow_len": [config.FLOW_MIN_LEN, config.FLOW_MAX_LEN],
            "tone": "direct",
            "avoid_medical": True
        }
    }
    
    return packet
