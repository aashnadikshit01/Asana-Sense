"""Draw pose overlay on frame."""
import cv2
import numpy as np
from typing import Dict, Tuple, List, Set


# Skeleton connections
SKELETON_CONNECTIONS = [
    ("NOSE", "LEFT_SHOULDER"),
    ("NOSE", "RIGHT_SHOULDER"),
    ("LEFT_SHOULDER", "RIGHT_SHOULDER"),
    ("LEFT_SHOULDER", "LEFT_ELBOW"),
    ("LEFT_ELBOW", "LEFT_WRIST"),
    ("RIGHT_SHOULDER", "RIGHT_ELBOW"),
    ("RIGHT_ELBOW", "RIGHT_WRIST"),
    ("LEFT_SHOULDER", "LEFT_HIP"),
    ("RIGHT_SHOULDER", "RIGHT_HIP"),
    ("LEFT_HIP", "RIGHT_HIP"),
    ("LEFT_HIP", "LEFT_KNEE"),
    ("LEFT_KNEE", "LEFT_ANKLE"),
    ("RIGHT_HIP", "RIGHT_KNEE"),
    ("RIGHT_KNEE", "RIGHT_ANKLE"),
]


def draw_overlay(
    frame_bgr: np.ndarray,
    landmarks: Dict[str, Tuple[float, float, float, float]],
    pose_name: str,
    score: float,
    issues_top: List[dict]
) -> np.ndarray:
    """
    Draw skeleton overlay and annotations on frame.
    
    Args:
        frame_bgr: Input frame
        landmarks: Landmark dict (name -> (x, y, z, vis))
        pose_name: Detected pose name
        score: Pose score
        issues_top: Top issues to highlight
    
    Returns:
        Annotated frame
    """
    annotated = frame_bgr.copy()
    h, w = frame_bgr.shape[:2]
    
    # Get issue joints to highlight
    issue_joints: Set[str] = set()
    for issue in issues_top:
        issue_joints.update(issue.get("joints", []))
    
    # Draw skeleton connections
    for joint_a, joint_b in SKELETON_CONNECTIONS:
        if joint_a in landmarks and joint_b in landmarks:
            x1, y1, _, vis1 = landmarks[joint_a]
            x2, y2, _, vis2 = landmarks[joint_b]
            
            if vis1 > 0.5 and vis2 > 0.5:
                pt1 = (int(x1 * w), int(y1 * h))
                pt2 = (int(x2 * w), int(y2 * h))
                
                # Highlight if part of issue
                if joint_a in issue_joints or joint_b in issue_joints:
                    color = (0, 0, 255)  # Red for issues
                    thickness = 3
                else:
                    color = (0, 255, 0)  # Green for normal
                    thickness = 2
                
                cv2.line(annotated, pt1, pt2, color, thickness)
    
    # Draw joints
    for joint_name, (x, y, z, vis) in landmarks.items():
        if vis > 0.5:
            pt = (int(x * w), int(y * h))
            
            if joint_name in issue_joints:
                # Larger, red circle for issue joints
                cv2.circle(annotated, pt, 8, (0, 0, 255), -1)
                cv2.circle(annotated, pt, 10, (255, 255, 255), 2)
            else:
                # Normal joint
                cv2.circle(annotated, pt, 5, (0, 255, 0), -1)
    
    # Draw text overlay (top-left)
    text = f"{pose_name} | Score: {score:.0f}"
    
    # Add semi-transparent background for text
    text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
    cv2.rectangle(annotated, (5, 5), (15 + text_size[0], 35 + text_size[1]), (0, 0, 0), -1)
    cv2.rectangle(annotated, (5, 5), (15 + text_size[0], 35 + text_size[1]), (255, 255, 255), 2)
    
    cv2.putText(annotated, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    return annotated
