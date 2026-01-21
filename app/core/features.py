"""Feature extraction from pose landmarks."""
import numpy as np
from dataclasses import dataclass, field
from typing import Dict, Tuple


@dataclass
class Features:
    """Pose features extracted from landmarks."""
    angles_deg: Dict[str, float] = field(default_factory=dict)
    alignment: Dict[str, float] = field(default_factory=dict)
    symmetry: Dict[str, float] = field(default_factory=dict)
    quality: Dict[str, float] = field(default_factory=dict)


def normalize_landmarks(landmarks: Dict[str, Tuple[float, float, float, float]]) -> Dict[str, Tuple[float, float, float]]:
    """
    Normalize landmarks: translate to mid-hip origin and scale by torso length.
    
    Args:
        landmarks: dict of name -> (x, y, z, vis)
    
    Returns:
        dict of name -> (x, y, z) normalized
    """
    # Calculate mid-hip
    left_hip = np.array(landmarks["LEFT_HIP"][:3])
    right_hip = np.array(landmarks["RIGHT_HIP"][:3])
    mid_hip = (left_hip + right_hip) / 2
    
    # Calculate mid-shoulder
    left_shoulder = np.array(landmarks["LEFT_SHOULDER"][:3])
    right_shoulder = np.array(landmarks["RIGHT_SHOULDER"][:3])
    mid_shoulder = (left_shoulder + right_shoulder) / 2
    
    # Torso length (for scaling)
    torso_length = np.linalg.norm(mid_shoulder - mid_hip)
    if torso_length < 0.01:  # Avoid division by zero
        torso_length = 1.0
    
    # Normalize all landmarks
    normalized = {}
    for name, (x, y, z, vis) in landmarks.items():
        point = np.array([x, y, z])
        normalized_point = (point - mid_hip) / torso_length
        normalized[name] = tuple(normalized_point)
    
    return normalized


def angle(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    """
    Calculate angle at point b formed by points a-b-c in degrees.
    
    Args:
        a, b, c: 3D points as numpy arrays
    
    Returns:
        Angle in degrees (0-180)
    """
    ba = a - b
    bc = c - b
    
    # Normalize vectors
    ba_norm = np.linalg.norm(ba)
    bc_norm = np.linalg.norm(bc)
    
    if ba_norm < 1e-6 or bc_norm < 1e-6:
        return 0.0
    
    ba = ba / ba_norm
    bc = bc / bc_norm
    
    # Calculate angle
    cosine = np.dot(ba, bc)
    cosine = np.clip(cosine, -1.0, 1.0)
    angle_rad = np.arccos(cosine)
    
    return np.degrees(angle_rad)


def compute_features(landmarks_norm: Dict[str, Tuple[float, float, float]]) -> Features:
    """
    Compute features from normalized landmarks.
    
    Args:
        landmarks_norm: normalized landmarks dict
    
    Returns:
        Features object
    """
    features = Features()
    
    # Helper to get point
    def pt(name: str) -> np.ndarray:
        return np.array(landmarks_norm[name])
    
    # --- ANGLES ---
    # Arms
    features.angles_deg["left_elbow"] = angle(pt("LEFT_SHOULDER"), pt("LEFT_ELBOW"), pt("LEFT_WRIST"))
    features.angles_deg["right_elbow"] = angle(pt("RIGHT_SHOULDER"), pt("RIGHT_ELBOW"), pt("RIGHT_WRIST"))
    features.angles_deg["left_shoulder"] = angle(pt("LEFT_ELBOW"), pt("LEFT_SHOULDER"), pt("LEFT_HIP"))
    features.angles_deg["right_shoulder"] = angle(pt("RIGHT_ELBOW"), pt("RIGHT_SHOULDER"), pt("RIGHT_HIP"))
    
    # Legs
    features.angles_deg["left_knee"] = angle(pt("LEFT_HIP"), pt("LEFT_KNEE"), pt("LEFT_ANKLE"))
    features.angles_deg["right_knee"] = angle(pt("RIGHT_HIP"), pt("RIGHT_KNEE"), pt("RIGHT_ANKLE"))
    features.angles_deg["left_hip"] = angle(pt("LEFT_SHOULDER"), pt("LEFT_HIP"), pt("LEFT_KNEE"))
    features.angles_deg["right_hip"] = angle(pt("RIGHT_SHOULDER"), pt("RIGHT_HIP"), pt("RIGHT_KNEE"))
    
    # --- ALIGNMENT ---
    # Shoulder tilt (difference in y-coordinates)
    shoulder_tilt = abs(pt("LEFT_SHOULDER")[1] - pt("RIGHT_SHOULDER")[1])
    features.alignment["shoulder_tilt"] = float(shoulder_tilt)
    
    # Hip tilt
    hip_tilt = abs(pt("LEFT_HIP")[1] - pt("RIGHT_HIP")[1])
    features.alignment["hip_tilt"] = float(hip_tilt)
    
    # Torso lean (angle from vertical)
    mid_shoulder = (pt("LEFT_SHOULDER") + pt("RIGHT_SHOULDER")) / 2
    mid_hip = (pt("LEFT_HIP") + pt("RIGHT_HIP")) / 2
    torso_vector = mid_shoulder - mid_hip
    vertical = np.array([0, 1, 0])
    torso_lean = angle(vertical, np.array([0, 0, 0]), torso_vector)
    features.alignment["torso_lean"] = float(abs(torso_lean - 90))  # Deviation from vertical
    
    # --- SYMMETRY ---
    features.symmetry["knee_angle_diff"] = abs(
        features.angles_deg["left_knee"] - features.angles_deg["right_knee"]
    )
    features.symmetry["elbow_angle_diff"] = abs(
        features.angles_deg["left_elbow"] - features.angles_deg["right_elbow"]
    )
    features.symmetry["hip_angle_diff"] = abs(
        features.angles_deg["left_hip"] - features.angles_deg["right_hip"]
    )
    
    # --- QUALITY ---
    # Placeholder for now
    features.quality["stability"] = 0.8
    
    return features
