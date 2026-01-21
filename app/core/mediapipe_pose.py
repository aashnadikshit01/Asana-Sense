"""MediaPipe pose landmark extraction."""
import numpy as np
import mediapipe as mp
from typing import Dict, Tuple

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=1,
    enable_segmentation=False,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Landmark name mapping
LANDMARK_NAMES = {
    0: "NOSE",
    11: "LEFT_SHOULDER",
    12: "RIGHT_SHOULDER",
    13: "LEFT_ELBOW",
    14: "RIGHT_ELBOW",
    15: "LEFT_WRIST",
    16: "RIGHT_WRIST",
    23: "LEFT_HIP",
    24: "RIGHT_HIP",
    25: "LEFT_KNEE",
    26: "RIGHT_KNEE",
    27: "LEFT_ANKLE",
    28: "RIGHT_ANKLE",
}


def extract_landmarks(frame_bgr: np.ndarray) -> dict:
    """
    Extract pose landmarks from frame.
    
    Returns:
        dict with:
            ok: bool - whether extraction succeeded
            visibility_avg: float - average visibility score
            landmarks: dict[str, tuple] - name -> (x, y, z, vis) in normalized coords
            image_size: tuple - (width, height)
    """
    h, w = frame_bgr.shape[:2]
    
    # Convert BGR to RGB for MediaPipe
    frame_rgb = frame_bgr[:, :, ::-1]
    
    # Process the frame
    results = pose.process(frame_rgb)
    
    if not results.pose_landmarks:
        return {
            "ok": False,
            "visibility_avg": 0.0,
            "landmarks": {},
            "image_size": (w, h)
        }
    
    # Extract landmarks
    landmarks = {}
    visibilities = []
    
    for idx, name in LANDMARK_NAMES.items():
        lm = results.pose_landmarks.landmark[idx]
        landmarks[name] = (lm.x, lm.y, lm.z, lm.visibility)
        visibilities.append(lm.visibility)
    
    visibility_avg = np.mean(visibilities)
    
    return {
        "ok": True,
        "visibility_avg": float(visibility_avg),
        "landmarks": landmarks,
        "image_size": (w, h)
    }
