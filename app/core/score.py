"""Pose scoring and issue detection."""
from .features import Features
from typing import Tuple, Dict, List


def score_pose(pose_name: str, features: Features) -> Tuple[float, Dict[str, float], List[dict]]:
    """
    Score a detected pose and identify issues.
    
    Args:
        pose_name: Name of detected pose
        features: Computed features
    
    Returns:
        (total_score, subscores, issues) tuple
        - total_score: 0-100
        - subscores: breakdown by category
        - issues: list of dicts with {id, severity, evidence, joints}
    """
    subscores = {
        "angles": 0.0,
        "alignment": 0.0,
        "symmetry": 0.0,
        "stability": 0.0
    }
    issues = []
    
    if pose_name == "Unknown":
        return (0.0, subscores, issues)
    
    # Route to specific scorer
    if pose_name == "Downward Dog":
        return score_downward_dog(features)
    elif pose_name == "Plank":
        return score_plank(features)
    elif pose_name == "Warrior II":
        return score_warrior_ii(features)
    elif pose_name == "Chair":
        return score_chair(features)
    elif pose_name == "Tree":
        return score_tree(features)
    
    # Default scoring
    return (50.0, subscores, issues)


def score_downward_dog(features: Features) -> Tuple[float, Dict[str, float], List[dict]]:
    """Score Downward Dog pose."""
    subscores = {"angles": 0.0, "alignment": 0.0, "symmetry": 0.0, "stability": 0.0}
    issues = []
    
    # --- ANGLES (0-40) ---
    angle_score = 0.0
    
    # Elbows should be straight (170-180°)
    left_elbow = features.angles_deg.get("left_elbow", 0)
    right_elbow = features.angles_deg.get("right_elbow", 0)
    
    if 170 <= left_elbow <= 180:
        angle_score += 10
    elif left_elbow < 160:
        severity = (170 - left_elbow) / 40
        issues.append({
            "id": "left_elbow_bent",
            "severity": min(severity, 1.0),
            "evidence": {"measured": left_elbow, "target": "170-180"},
            "joints": ["LEFT_ELBOW", "LEFT_SHOULDER", "LEFT_WRIST"]
        })
    
    if 170 <= right_elbow <= 180:
        angle_score += 10
    elif right_elbow < 160:
        severity = (170 - right_elbow) / 40
        issues.append({
            "id": "right_elbow_bent",
            "severity": min(severity, 1.0),
            "evidence": {"measured": right_elbow, "target": "170-180"},
            "joints": ["RIGHT_ELBOW", "RIGHT_SHOULDER", "RIGHT_WRIST"]
        })
    
    # Knees should be straight or slightly bent (160-180°)
    left_knee = features.angles_deg.get("left_knee", 0)
    right_knee = features.angles_deg.get("right_knee", 0)
    
    if 160 <= left_knee <= 180:
        angle_score += 10
    elif left_knee < 150:
        severity = (160 - left_knee) / 40
        issues.append({
            "id": "left_knee_bent",
            "severity": min(severity, 1.0),
            "evidence": {"measured": left_knee, "target": "160-180"},
            "joints": ["LEFT_KNEE", "LEFT_HIP", "LEFT_ANKLE"]
        })
    
    if 160 <= right_knee <= 180:
        angle_score += 10
    elif right_knee < 150:
        severity = (160 - right_knee) / 40
        issues.append({
            "id": "right_knee_bent",
            "severity": min(severity, 1.0),
            "evidence": {"measured": right_knee, "target": "160-180"},
            "joints": ["RIGHT_KNEE", "RIGHT_HIP", "RIGHT_ANKLE"]
        })
    
    subscores["angles"] = angle_score
    
    # --- ALIGNMENT (0-25) ---
    alignment_score = 0.0
    
    # Minimal shoulder tilt
    shoulder_tilt = features.alignment.get("shoulder_tilt", 1.0)
    if shoulder_tilt < 0.05:
        alignment_score += 15
    elif shoulder_tilt > 0.15:
        issues.append({
            "id": "shoulder_tilt",
            "severity": min(shoulder_tilt * 3, 1.0),
            "evidence": {"measured": shoulder_tilt, "target": "<0.05"},
            "joints": ["LEFT_SHOULDER", "RIGHT_SHOULDER"]
        })
    else:
        alignment_score += 10
    
    # Minimal hip tilt
    hip_tilt = features.alignment.get("hip_tilt", 1.0)
    if hip_tilt < 0.05:
        alignment_score += 10
    elif hip_tilt > 0.15:
        issues.append({
            "id": "hip_tilt",
            "severity": min(hip_tilt * 3, 1.0),
            "evidence": {"measured": hip_tilt, "target": "<0.05"},
            "joints": ["LEFT_HIP", "RIGHT_HIP"]
        })
    else:
        alignment_score += 5
    
    subscores["alignment"] = alignment_score
    
    # --- SYMMETRY (0-20) ---
    symmetry_score = 0.0
    
    knee_diff = features.symmetry.get("knee_angle_diff", 0)
    if knee_diff < 5:
        symmetry_score += 10
    elif knee_diff > 15:
        issues.append({
            "id": "asymmetric_knees",
            "severity": min(knee_diff / 30, 1.0),
            "evidence": {"measured": knee_diff, "target": "<5"},
            "joints": ["LEFT_KNEE", "RIGHT_KNEE"]
        })
    else:
        symmetry_score += 5
    
    elbow_diff = features.symmetry.get("elbow_angle_diff", 0)
    if elbow_diff < 5:
        symmetry_score += 10
    elif elbow_diff > 15:
        issues.append({
            "id": "asymmetric_elbows",
            "severity": min(elbow_diff / 30, 1.0),
            "evidence": {"measured": elbow_diff, "target": "<5"},
            "joints": ["LEFT_ELBOW", "RIGHT_ELBOW"]
        })
    else:
        symmetry_score += 5
    
    subscores["symmetry"] = symmetry_score
    
    # --- STABILITY (0-15) ---
    subscores["stability"] = 12.0  # Placeholder
    
    # Total score
    total = sum(subscores.values())
    
    # Sort issues by severity
    issues.sort(key=lambda x: x["severity"], reverse=True)
    
    return (total, subscores, issues)


def score_plank(features: Features) -> Tuple[float, Dict[str, float], List[dict]]:
    """Score Plank pose."""
    subscores = {"angles": 0.0, "alignment": 0.0, "symmetry": 0.0, "stability": 0.0}
    issues = []
    
    # Elbows straight
    left_elbow = features.angles_deg.get("left_elbow", 0)
    right_elbow = features.angles_deg.get("right_elbow", 0)
    
    if 170 <= left_elbow <= 180:
        subscores["angles"] += 20
    else:
        issues.append({
            "id": "plank_elbow_bent",
            "severity": abs(175 - left_elbow) / 50,
            "evidence": {"measured": left_elbow, "target": "170-180"},
            "joints": ["LEFT_ELBOW"]
        })
    
    if 170 <= right_elbow <= 180:
        subscores["angles"] += 20
    else:
        issues.append({
            "id": "plank_elbow_bent_right",
            "severity": abs(175 - right_elbow) / 50,
            "evidence": {"measured": right_elbow, "target": "170-180"},
            "joints": ["RIGHT_ELBOW"]
        })
    
    # Body straight (low torso lean)
    torso_lean = features.alignment.get("torso_lean", 90)
    if torso_lean < 10:
        subscores["alignment"] += 25
    else:
        issues.append({
            "id": "plank_body_not_straight",
            "severity": min(torso_lean / 30, 1.0),
            "evidence": {"measured": torso_lean, "target": "<10"},
            "joints": ["LEFT_SHOULDER", "RIGHT_SHOULDER", "LEFT_HIP", "RIGHT_HIP"]
        })
        subscores["alignment"] += max(0, 25 - torso_lean)
    
    subscores["symmetry"] = 15.0
    subscores["stability"] = 12.0
    
    total = sum(subscores.values())
    issues.sort(key=lambda x: x["severity"], reverse=True)
    return (total, subscores, issues)


def score_warrior_ii(features: Features) -> Tuple[float, Dict[str, float], List[dict]]:
    """Score Warrior II pose."""
    subscores = {"angles": 0.0, "alignment": 0.0, "symmetry": 0.0, "stability": 0.0}
    issues = []
    
    left_knee = features.angles_deg.get("left_knee", 180)
    right_knee = features.angles_deg.get("right_knee", 180)
    
    # Determine front knee (more bent one)
    front_knee = left_knee if left_knee < right_knee else right_knee
    back_knee = right_knee if left_knee < right_knee else left_knee
    front_side = "left" if left_knee < right_knee else "right"
    
    # Front knee should be ~90°
    if 85 <= front_knee <= 95:
        subscores["angles"] += 25
    else:
        issues.append({
            "id": "front_knee_angle",
            "severity": abs(90 - front_knee) / 40,
            "evidence": {"measured": front_knee, "target": "85-95"},
            "joints": [f"{front_side.upper()}_KNEE"]
        })
        subscores["angles"] += max(0, 25 - abs(90 - front_knee) / 2)
    
    # Back leg straight
    if back_knee > 160:
        subscores["angles"] += 15
    else:
        issues.append({
            "id": "back_knee_bent",
            "severity": (160 - back_knee) / 60,
            "evidence": {"measured": back_knee, "target": ">160"},
            "joints": [f"{'LEFT' if front_side == 'right' else 'RIGHT'}_KNEE"]
        })
    
    subscores["alignment"] = 20.0
    subscores["symmetry"] = 15.0
    subscores["stability"] = 12.0
    
    total = sum(subscores.values())
    issues.sort(key=lambda x: x["severity"], reverse=True)
    return (total, subscores, issues)


def score_chair(features: Features) -> Tuple[float, Dict[str, float], List[dict]]:
    """Score Chair pose."""
    subscores = {"angles": 0.0, "alignment": 0.0, "symmetry": 0.0, "stability": 0.0}
    issues = []
    
    left_knee = features.angles_deg.get("left_knee", 180)
    right_knee = features.angles_deg.get("right_knee", 180)
    
    # Both knees bent ~90°
    if 80 <= left_knee <= 100:
        subscores["angles"] += 20
    else:
        issues.append({
            "id": "chair_left_knee",
            "severity": abs(90 - left_knee) / 40,
            "evidence": {"measured": left_knee, "target": "80-100"},
            "joints": ["LEFT_KNEE"]
        })
    
    if 80 <= right_knee <= 100:
        subscores["angles"] += 20
    else:
        issues.append({
            "id": "chair_right_knee",
            "severity": abs(90 - right_knee) / 40,
            "evidence": {"measured": right_knee, "target": "80-100"},
            "joints": ["RIGHT_KNEE"]
        })
    
    subscores["alignment"] = 20.0
    subscores["symmetry"] = 18.0
    subscores["stability"] = 12.0
    
    total = sum(subscores.values())
    issues.sort(key=lambda x: x["severity"], reverse=True)
    return (total, subscores, issues)


def score_tree(features: Features) -> Tuple[float, Dict[str, float], List[dict]]:
    """Score Tree pose."""
    subscores = {"angles": 0.0, "alignment": 0.0, "symmetry": 0.0, "stability": 0.0}
    issues = []
    
    # High asymmetry is good for tree
    knee_diff = features.symmetry.get("knee_angle_diff", 0)
    if knee_diff > 60:
        subscores["angles"] = 35.0
    else:
        issues.append({
            "id": "tree_insufficient_asymmetry",
            "severity": (60 - knee_diff) / 60,
            "evidence": {"measured": knee_diff, "target": ">60"},
            "joints": ["LEFT_KNEE", "RIGHT_KNEE"]
        })
        subscores["angles"] = knee_diff / 2
    
    # Good alignment
    shoulder_tilt = features.alignment.get("shoulder_tilt", 1.0)
    if shoulder_tilt < 0.08:
        subscores["alignment"] = 25.0
    else:
        issues.append({
            "id": "tree_shoulder_tilt",
            "severity": min(shoulder_tilt * 5, 1.0),
            "evidence": {"measured": shoulder_tilt, "target": "<0.08"},
            "joints": ["LEFT_SHOULDER", "RIGHT_SHOULDER"]
        })
        subscores["alignment"] = max(0, 25 - shoulder_tilt * 100)
    
    subscores["symmetry"] = 10.0  # Low because asymmetry is expected
    subscores["stability"] = 12.0
    
    total = sum(subscores.values())
    issues.sort(key=lambda x: x["severity"], reverse=True)
    return (total, subscores, issues)
