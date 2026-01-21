"""Camera quality assessment."""
import cv2
import numpy as np
from typing import Dict


def estimate_quality(frame_bgr: np.ndarray) -> Dict:
    """
    Estimate camera/frame quality.
    
    Args:
        frame_bgr: Input frame
    
    Returns:
        dict with quality metrics
    """
    # Convert to grayscale for analysis
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    
    # --- LIGHTING ---
    mean_brightness = np.mean(gray)
    if mean_brightness < 80:
        lighting_bucket = "low"
    elif mean_brightness > 180:
        lighting_bucket = "high"
    else:
        lighting_bucket = "ok"
    
    # --- BLUR (using Laplacian variance) ---
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    blur_score = float(np.var(laplacian))
    
    # --- BODY IN FRAME (proxy based on edge detection) ---
    edges = cv2.Canny(gray, 50, 150)
    edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
    body_in_frame_proxy = float(edge_density)
    
    return {
        "lighting_bucket": lighting_bucket,
        "blur_score": blur_score,
        "body_in_frame_proxy": body_in_frame_proxy,
        "mean_brightness": float(mean_brightness)
    }
