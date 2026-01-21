"""Test feature extraction."""
import numpy as np
from app.core.features import angle, normalize_landmarks, compute_features


def test_angle():
    """Test angle calculation."""
    # 90 degree angle
    a = np.array([0, 1, 0])
    b = np.array([0, 0, 0])
    c = np.array([1, 0, 0])
    
    result = angle(a, b, c)
    assert 89 < result < 91, f"Expected ~90 degrees, got {result}"


def test_angle_straight():
    """Test straight line angle."""
    a = np.array([0, 0, 0])
    b = np.array([1, 0, 0])
    c = np.array([2, 0, 0])
    
    result = angle(a, b, c)
    assert 179 < result < 181, f"Expected ~180 degrees, got {result}"


def test_normalize_landmarks():
    """Test landmark normalization."""
    # Create dummy landmarks
    landmarks = {
        "LEFT_SHOULDER": (0.4, 0.3, 0, 0.9),
        "RIGHT_SHOULDER": (0.6, 0.3, 0, 0.9),
        "LEFT_HIP": (0.4, 0.7, 0, 0.9),
        "RIGHT_HIP": (0.6, 0.7, 0, 0.9),
        "LEFT_ELBOW": (0.3, 0.5, 0, 0.9),
        "RIGHT_ELBOW": (0.7, 0.5, 0, 0.9),
        "LEFT_WRIST": (0.2, 0.7, 0, 0.9),
        "RIGHT_WRIST": (0.8, 0.7, 0, 0.9),
        "LEFT_KNEE": (0.4, 0.9, 0, 0.9),
        "RIGHT_KNEE": (0.6, 0.9, 0, 0.9),
        "LEFT_ANKLE": (0.4, 1.1, 0, 0.9),
        "RIGHT_ANKLE": (0.6, 1.1, 0, 0.9),
        "NOSE": (0.5, 0.1, 0, 0.9),
    }
    
    normalized = normalize_landmarks(landmarks)
    
    # Check that mid-hip is at origin
    left_hip = np.array(normalized["LEFT_HIP"])
    right_hip = np.array(normalized["RIGHT_HIP"])
    mid_hip = (left_hip + right_hip) / 2
    
    assert np.allclose(mid_hip, [0, 0, 0], atol=1e-6)


def test_compute_features():
    """Test feature computation."""
    # Create dummy normalized landmarks
    landmarks_norm = {
        "LEFT_SHOULDER": (0, 1, 0),
        "RIGHT_SHOULDER": (0.2, 1, 0),
        "LEFT_HIP": (0, 0, 0),
        "RIGHT_HIP": (0.2, 0, 0),
        "LEFT_ELBOW": (0, 0.7, 0),
        "RIGHT_ELBOW": (0.2, 0.7, 0),
        "LEFT_WRIST": (0, 0.4, 0),
        "RIGHT_WRIST": (0.2, 0.4, 0),
        "LEFT_KNEE": (0, -0.5, 0),
        "RIGHT_KNEE": (0.2, -0.5, 0),
        "LEFT_ANKLE": (0, -1, 0),
        "RIGHT_ANKLE": (0.2, -1, 0),
        "NOSE": (0.1, 1.2, 0),
    }
    
    features = compute_features(landmarks_norm)
    
    # Check that features are computed
    assert "left_elbow" in features.angles_deg
    assert "right_elbow" in features.angles_deg
    assert "shoulder_tilt" in features.alignment
    assert "knee_angle_diff" in features.symmetry


if __name__ == "__main__":
    test_angle()
    test_angle_straight()
    test_normalize_landmarks()
    test_compute_features()
    print("All tests passed!")
