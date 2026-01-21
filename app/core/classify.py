"""Rule-based pose classification."""
from .features import Features
from typing import Tuple


def predict_pose(features: Features) -> Tuple[str, float]:
    """
    Classify pose based on features using rule-based logic.
    
    Args:
        features: Computed features
    
    Returns:
        (pose_name, confidence) tuple
    """
    scores = {}
    
    # --- DOWNWARD DOG ---
    # Characteristics: hips high, arms and legs extended, body forms inverted V
    dd_score = 0.0
    # Extended arms (elbows ~170-180°)
    if 160 <= features.angles_deg.get("left_elbow", 0) <= 180:
        dd_score += 0.3
    if 160 <= features.angles_deg.get("right_elbow", 0) <= 180:
        dd_score += 0.3
    # Extended legs (knees ~170-180°)
    if 160 <= features.angles_deg.get("left_knee", 0) <= 180:
        dd_score += 0.2
    if 160 <= features.angles_deg.get("right_knee", 0) <= 180:
        dd_score += 0.2
    scores["Downward Dog"] = dd_score
    
    # --- PLANK ---
    # Characteristics: body straight and horizontal, arms extended
    plank_score = 0.0
    # Extended arms
    if 160 <= features.angles_deg.get("left_elbow", 0) <= 180:
        plank_score += 0.25
    if 160 <= features.angles_deg.get("right_elbow", 0) <= 180:
        plank_score += 0.25
    # Shoulders ~90° (arms perpendicular to torso)
    if 80 <= features.angles_deg.get("left_shoulder", 0) <= 100:
        plank_score += 0.2
    if 80 <= features.angles_deg.get("right_shoulder", 0) <= 100:
        plank_score += 0.2
    # Low torso lean (body horizontal)
    if features.alignment.get("torso_lean", 90) < 20:
        plank_score += 0.1
    scores["Plank"] = plank_score
    
    # --- WARRIOR II ---
    # Characteristics: front knee bent ~90°, back leg straight, arms extended sideways
    w2_score = 0.0
    left_knee = features.angles_deg.get("left_knee", 180)
    right_knee = features.angles_deg.get("right_knee", 180)
    
    # One knee bent, one straight
    if (80 <= left_knee <= 110 and 160 <= right_knee <= 180) or \
       (80 <= right_knee <= 110 and 160 <= left_knee <= 180):
        w2_score += 0.4
    
    # Arms extended
    if 160 <= features.angles_deg.get("left_elbow", 0) <= 180:
        w2_score += 0.2
    if 160 <= features.angles_deg.get("right_elbow", 0) <= 180:
        w2_score += 0.2
    
    # Shoulders extended (arms out to sides)
    if 140 <= features.angles_deg.get("left_shoulder", 0) <= 180:
        w2_score += 0.1
    if 140 <= features.angles_deg.get("right_shoulder", 0) <= 180:
        w2_score += 0.1
    scores["Warrior II"] = w2_score
    
    # --- CHAIR ---
    # Characteristics: knees bent ~90°, torso upright or slightly forward
    chair_score = 0.0
    # Both knees bent
    if 70 <= left_knee <= 110:
        chair_score += 0.3
    if 70 <= right_knee <= 110:
        chair_score += 0.3
    # Hips bent
    if 70 <= features.angles_deg.get("left_hip", 180) <= 110:
        chair_score += 0.2
    if 70 <= features.angles_deg.get("right_hip", 180) <= 110:
        chair_score += 0.2
    scores["Chair"] = chair_score
    
    # --- TREE ---
    # Characteristics: one leg straight (standing), one knee bent, asymmetric
    tree_score = 0.0
    knee_diff = features.symmetry.get("knee_angle_diff", 0)
    
    # High asymmetry in knees
    if knee_diff > 60:
        tree_score += 0.4
    
    # One knee very bent, one straight
    if (left_knee < 90 and right_knee > 160) or (right_knee < 90 and left_knee > 160):
        tree_score += 0.4
    
    # Good alignment (minimal shoulder/hip tilt)
    if features.alignment.get("shoulder_tilt", 1) < 0.1:
        tree_score += 0.1
    if features.alignment.get("hip_tilt", 1) < 0.1:
        tree_score += 0.1
    scores["Tree"] = tree_score
    
    # Get best match
    if not scores:
        return ("Unknown", 0.0)
    
    best_pose = max(scores.items(), key=lambda x: x[1])
    pose_name, confidence = best_pose
    
    # Return Unknown if confidence too low
    if confidence < 0.60:
        return ("Unknown", confidence)
    
    return (pose_name, confidence)
