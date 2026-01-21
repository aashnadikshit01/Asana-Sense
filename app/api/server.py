"""FastAPI server with WebSocket endpoint."""
import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .schemas import FrameIn, CoachOut, b64_to_bytes, bytes_to_b64
from ..core.mediapipe_pose import extract_landmarks
from ..core.features import normalize_landmarks, compute_features
from ..core.classify import predict_pose
from ..core.score import score_pose
from ..core.overlay import draw_overlay
from ..core.analysis_packet import make_analysis_packet
from ..core.camera_quality import estimate_quality
from ..llm.gemini_client import gemini_coach
from ..llm.gemini_schemas import get_fallback_output
from ..db.init_db import repo
from ..config import config


app = FastAPI(title="Yoga Coach API")


# --- REST Endpoints ---

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/favorites")
async def get_favorites(user_id: str):
    """Get user's favorite poses."""
    favorites = repo.list_favorites(user_id)
    return {"user_id": user_id, "favorites": favorites}


class FavoriteRequest(BaseModel):
    user_id: str
    pose_name: str


@app.post("/favorites")
async def add_favorite(request: FavoriteRequest):
    """Add a favorite pose."""
    repo.add_favorite(request.user_id, request.pose_name)
    return {"status": "added", "pose_name": request.pose_name}


@app.delete("/favorites")
async def remove_favorite(request: FavoriteRequest):
    """Remove a favorite pose."""
    repo.remove_favorite(request.user_id, request.pose_name)
    return {"status": "removed", "pose_name": request.pose_name}


# --- WebSocket Endpoint ---

@app.websocket("/ws/coach")
async def websocket_coach(websocket: WebSocket):
    """
    WebSocket endpoint for real-time coaching.
    
    Protocol:
    - Receive: FrameIn (base64 JPEG + metadata)
    - Send: CoachOut (annotated frame + coaching data)
    """
    await websocket.accept()
    
    try:
        while True:
            # Receive frame
            data = await websocket.receive_json()
            frame_in = FrameIn(**data)
            
            # Decode JPEG
            jpeg_bytes = b64_to_bytes(frame_in.jpeg_b64)
            frame_bgr = cv2.imdecode(
                np.frombuffer(jpeg_bytes, dtype=np.uint8),
                cv2.IMREAD_COLOR
            )
            
            # Resize to target width
            h, w = frame_bgr.shape[:2]
            if w != config.FRAME_WIDTH:
                aspect = h / w
                new_h = int(config.FRAME_WIDTH * aspect)
                frame_bgr = cv2.resize(frame_bgr, (config.FRAME_WIDTH, new_h))
            
            # --- CAMERA QUALITY ---
            camera_quality = estimate_quality(frame_bgr)
            
            # --- EXTRACT LANDMARKS ---
            mp_result = extract_landmarks(frame_bgr)
            
            # Initialize response variables
            pose_name = "Unknown"
            confidence = 0.0
            score = 0.0
            subscores = {"angles": 0.0, "alignment": 0.0, "symmetry": 0.0, "stability": 0.0}
            issues_top = []
            camera_tips = []
            
            if not mp_result["ok"] or mp_result["visibility_avg"] < config.VISIBILITY_MIN:
                # Low visibility / detection failed
                pose_name = "Unknown"
                confidence = 0.0
                
                # Generate camera tips
                if camera_quality["lighting_bucket"] == "low":
                    camera_tips.append("Increase lighting")
                elif camera_quality["lighting_bucket"] == "high":
                    camera_tips.append("Reduce harsh lighting")
                
                if camera_quality["blur_score"] < 100:
                    camera_tips.append("Clean camera lens / improve focus")
                
                camera_tips.append("Ensure full body is visible in frame")
                
                # Draw simple overlay
                annotated = frame_bgr.copy()
                cv2.putText(
                    annotated,
                    "Adjust camera position",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )
                
                # Get Gemini fallback
                analysis_packet = {
                    "pose": {"name": pose_name, "confidence": confidence},
                    "score": score,
                    "subscores": subscores,
                    "checks": [],
                    "camera_quality": camera_quality,
                    "constraints": {}
                }
                gemini_output = gemini_coach.generate(analysis_packet)
                
            else:
                # Good detection
                landmarks = mp_result["landmarks"]
                
                # Normalize and compute features
                landmarks_norm = normalize_landmarks(landmarks)
                features = compute_features(landmarks_norm)
                
                # Classify pose
                pose_name, confidence = predict_pose(features)
                
                # Score pose
                score, subscores, issues = score_pose(pose_name, features)
                issues_top = issues[:config.ISSUE_TOP_K]
                
                # Draw overlay
                annotated = draw_overlay(
                    frame_bgr,
                    landmarks,
                    pose_name,
                    score,
                    issues_top
                )
                
                # Create analysis packet
                analysis_packet = make_analysis_packet(
                    user_id=frame_in.user_id,
                    pose_name=pose_name,
                    confidence=confidence,
                    score=score,
                    subscores=subscores,
                    features=features,
                    issues_top=issues_top,
                    camera_quality=camera_quality
                )
                
                # Get Gemini coaching
                gemini_output = gemini_coach.generate(analysis_packet)
            
            # --- PERSONAL BEST & LOGGING ---
            personal_best = False
            prev_best = None
            
            if pose_name != "Unknown" and score > 0:
                personal_best, prev_best = repo.update_best_if_improved(
                    frame_in.user_id,
                    pose_name,
                    score
                )
                
                # Log attempt (optional, can be throttled)
                repo.log_attempt(
                    frame_in.user_id,
                    pose_name,
                    score,
                    subscores,
                    issues_top
                )
            
            # --- ENCODE ANNOTATED FRAME ---
            _, jpeg_encoded = cv2.imencode('.jpg', annotated)
            annotated_b64 = bytes_to_b64(jpeg_encoded.tobytes())
            
            # --- BUILD RESPONSE ---
            response = CoachOut(
                frame_id=frame_in.frame_id,
                pose_name=pose_name,
                confidence=confidence,
                score=score,
                subscores=subscores,
                top_issues=issues_top,
                cues=gemini_output.get("cues", []),
                ease=gemini_output.get("ease", []),
                challenge=gemini_output.get("challenge", []),
                flow=gemini_output.get("flow", []),
                annotated_jpeg_b64=annotated_b64,
                personal_best=personal_best,
                prev_best=prev_best,
                camera_tips=camera_tips
            )
            
            # Send response
            await websocket.send_json(response.model_dump())
            
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
        import traceback
        traceback.print_exc()
