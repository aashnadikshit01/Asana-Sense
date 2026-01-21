"""Gemini API client."""
import json
import time
from typing import Optional, Dict
from google import genai
from google.genai import types
from .gemini_schemas import validate_gemini_output, get_fallback_output
from .prompts import SYSTEM_PROMPT, build_user_prompt
from .cache import gemini_cache
from ..config import config


class GeminiCoach:
    """Gemini-based yoga coach."""
    
    def __init__(self):
        self.client = None
        self.last_call_time = 0
        self.last_pose_name = ""
        self.last_score = 0.0
        self.last_issue_ids = []
        self.last_response = None
        
        # Initialize client if enabled
        if config.GEMINI_ENABLED and config.GEMINI_API_KEY:
            try:
                self.client = genai.Client(api_key=config.GEMINI_API_KEY)
            except Exception as e:
                print(f"Warning: Failed to initialize Gemini client: {e}")
                self.client = None
    
    def should_call_gemini(
        self,
        pose_name: str,
        issues_top: list,
        score: float
    ) -> bool:
        """
        Determine if we should call Gemini or reuse last response.
        
        Args:
            pose_name: Current pose name
            issues_top: Current top issues
            score: Current score
        
        Returns:
            True if should call, False if should reuse
        """
        now = time.time()
        
        # Always call on first run
        if self.last_response is None:
            return True
        
        # Check time threshold
        time_elapsed = now - self.last_call_time
        if time_elapsed < config.GEMINI_MIN_INTERVAL_SEC:
            # Not enough time passed, check if significant change
            pose_changed = pose_name != self.last_pose_name
            
            current_issue_ids = [issue["id"] for issue in issues_top]
            issues_changed = set(current_issue_ids) != set(self.last_issue_ids)
            
            score_changed = abs(score - self.last_score) >= 5
            
            if not (pose_changed or issues_changed or score_changed):
                return False
        
        return True
    
    def generate(self, analysis_packet: dict) -> dict:
        """
        Generate coaching response from analysis packet.
        
        Args:
            analysis_packet: Analysis data
        
        Returns:
            Coaching response dict
        """
        pose_name = analysis_packet["pose"]["name"]
        score = analysis_packet["score"]
        issues = analysis_packet.get("checks", [])
        issue_ids = [issue["id"] for issue in issues]
        camera_quality = analysis_packet.get("camera_quality", {})
        
        # Check cache first
        cached = gemini_cache.get(pose_name, score, issue_ids)
        if cached:
            return cached
        
        # Check if Gemini is enabled and available
        if not config.GEMINI_ENABLED or not self.client:
            fallback = get_fallback_output(pose_name, camera_quality)
            return fallback
        
        # Check throttling
        if not self.should_call_gemini(pose_name, issues, score):
            if self.last_response:
                return self.last_response
        
        # Call Gemini
        try:
            prompt = build_user_prompt(analysis_packet)
            
            response = self.client.models.generate_content(
                model=config.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.7,
                    response_mime_type="application/json",
                )
            )
            
            # Parse JSON response
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            output = json.loads(response_text)
            
            # Validate output
            if not validate_gemini_output(output):
                print("Warning: Gemini output validation failed, using fallback")
                output = get_fallback_output(pose_name, camera_quality)
            
            # Cache and store
            gemini_cache.set(pose_name, score, issue_ids, output)
            self.last_response = output
            self.last_call_time = time.time()
            self.last_pose_name = pose_name
            self.last_score = score
            self.last_issue_ids = issue_ids
            
            return output
            
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            fallback = get_fallback_output(pose_name, camera_quality)
            return fallback


# Global instance
gemini_coach = GeminiCoach()
