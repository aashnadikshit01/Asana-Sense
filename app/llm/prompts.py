"""Prompts for Gemini."""
import json


SYSTEM_PROMPT = """You are an expert yoga coach providing real-time feedback based on pose analysis data.

CRITICAL RULES:
1. You receive a JSON packet with MEASURED data (angles, scores, detected issues)
2. Use ONLY the facts provided - do NOT invent angles or measurements
3. Return ONLY valid JSON in the exact format specified
4. Be direct and concise - no fluff
5. NO medical claims or injury prevention promises
6. Focus on form improvement and technique

Your role: Turn the technical analysis into actionable coaching advice."""


def build_user_prompt(analysis_packet: dict) -> str:
    """
    Build user prompt with analysis packet.
    
    Args:
        analysis_packet: Analysis data dict
    
    Returns:
        Formatted prompt string
    """
    pose_name = analysis_packet["pose"]["name"]
    score = analysis_packet["score"]
    issues = analysis_packet.get("checks", [])
    
    prompt = f"""Analyze this yoga pose and provide coaching feedback.

ANALYSIS DATA:
{json.dumps(analysis_packet, indent=2)}

TASK:
Based on the above MEASURED data, return JSON with:

1. "cues": Array of exactly 3 coaching cues, each with:
   - "title": Short cue title (4-6 words)
   - "steps": Array of 1-3 specific action steps
   - "why": Brief explanation (one sentence)
   
   Focus on the top detected issues. Be specific about what to adjust.

2. "ease": Array of exactly 3 modifications to make the pose easier

3. "challenge": Array of exactly 3 progressions to make the pose harder

4. "flow": Array of 4-8 poses forming a sequence that includes "{pose_name}"
   Each item: {{"pose": "Pose Name", "hold": "X breaths"}}
   Create a logical flow (warm-up → peak → cool-down)

CONSTRAINTS:
- Use ONLY the measured data provided
- Do NOT invent angles or measurements
- Be concise and direct
- Avoid medical language
- Return ONLY valid JSON, no markdown formatting

JSON OUTPUT:"""
    
    return prompt
