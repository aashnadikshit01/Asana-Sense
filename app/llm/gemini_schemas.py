"""Gemini output schemas and validation."""
from typing import List, Dict


def validate_gemini_output(output: dict) -> bool:
    """
    Validate Gemini output matches expected schema.
    
    Expected schema:
    {
        "cues": [{"title": str, "steps": [str], "why": str}],  # 3 items
        "ease": [str],  # 3 items
        "challenge": [str],  # 3 items
        "flow": [{"pose": str, "hold": str}]  # 4-8 items
    }
    """
    try:
        # Check top-level keys
        required_keys = ["cues", "ease", "challenge", "flow"]
        if not all(key in output for key in required_keys):
            return False
        
        # Validate cues
        cues = output["cues"]
        if not isinstance(cues, list) or len(cues) != 3:
            return False
        for cue in cues:
            if not all(key in cue for key in ["title", "steps", "why"]):
                return False
            if not isinstance(cue["steps"], list):
                return False
        
        # Validate ease
        if not isinstance(output["ease"], list) or len(output["ease"]) != 3:
            return False
        
        # Validate challenge
        if not isinstance(output["challenge"], list) or len(output["challenge"]) != 3:
            return False
        
        # Validate flow
        flow = output["flow"]
        if not isinstance(flow, list) or not (4 <= len(flow) <= 8):
            return False
        for item in flow:
            if not all(key in item for key in ["pose", "hold"]):
                return False
        
        return True
    except (KeyError, TypeError, AttributeError):
        return False


def get_fallback_output(pose_name: str, camera_quality: Dict) -> dict:
    """
    Get fallback output when Gemini fails or pose is Unknown.
    
    Args:
        pose_name: Detected pose name
        camera_quality: Camera quality metrics
    
    Returns:
        Safe fallback output
    """
    if pose_name == "Unknown":
        # Camera tips for unknown poses
        tips = []
        
        if camera_quality.get("lighting_bucket") == "low":
            tips.append("Increase lighting in your space")
        elif camera_quality.get("lighting_bucket") == "high":
            tips.append("Reduce harsh lighting or backlighting")
        
        if camera_quality.get("blur_score", 0) < 100:
            tips.append("Ensure camera lens is clean and in focus")
        
        tips.append("Step back so your full body is visible")
        
        # Pad to 3
        while len(tips) < 3:
            tips.append("Adjust your position in frame")
        
        return {
            "cues": [
                {"title": "Camera Setup", "steps": tips[:3], "why": "Better visibility helps with pose detection"}
            ],
            "ease": ["Stand still in view", "Ensure good lighting", "Keep full body visible"],
            "challenge": ["Try a simple pose like Mountain Pose", "Raise arms overhead", "Stand on one foot"],
            "flow": [
                {"pose": "Mountain Pose", "hold": "3 breaths"},
                {"pose": "Forward Fold", "hold": "3 breaths"},
                {"pose": "Halfway Lift", "hold": "1 breath"},
                {"pose": "Mountain Pose", "hold": "2 breaths"}
            ]
        }
    
    # Generic fallback for known poses
    return {
        "cues": [
            {"title": "Maintain Form", "steps": ["Keep breathing steady", "Engage core muscles"], "why": "Stability and breath are key"},
            {"title": "Check Alignment", "steps": ["Keep spine neutral", "Distribute weight evenly"], "why": "Proper alignment prevents strain"},
            {"title": "Hold Steady", "steps": ["Avoid rushing", "Focus on your breath"], "why": "Patience builds strength"}
        ],
        "ease": [
            "Reduce range of motion slightly",
            "Use support like a wall or chair",
            "Take more frequent breaks"
        ],
        "challenge": [
            "Hold the pose for 5 more breaths",
            "Deepen the stretch gradually",
            "Try closing your eyes for balance"
        ],
        "flow": [
            {"pose": "Mountain Pose", "hold": "3 breaths"},
            {"pose": pose_name, "hold": "5 breaths"},
            {"pose": "Child's Pose", "hold": "5 breaths"},
            {"pose": "Mountain Pose", "hold": "2 breaths"}
        ]
    }
