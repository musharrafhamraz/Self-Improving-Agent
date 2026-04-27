"""LLM interaction service"""

import json
from typing import Optional
from groq import Groq
from src.core.config import settings


class LLMService:
    """Service for interacting with Groq API"""
    
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
    
    def generate(self, prompt: str) -> str:
        """Generate text from prompt"""
        try:
            response = self.client.chat.completions.create(
                model=settings.MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=settings.MAX_TOKENS,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[LLM] Error generating text: {e}")
            return ""
    
    def generate_json(self, prompt: str, default: Optional[dict] = None) -> dict:
        """Generate JSON response from prompt"""
        try:
            text = self.generate(prompt)
            return json.loads(text)
        except Exception as e:
            print(f"[LLM] Error parsing JSON: {e}")
            return default or {}
    
    def score_output(self, prompt: str) -> float:
        """Generate score from prompt (0.0-1.0)"""
        try:
            result = self.generate_json(prompt, {"score": 0.5})
            score = float(result.get("score", 0.5))
            return max(0.0, min(1.0, score))
        except Exception as e:
            print(f"[LLM] Error scoring output: {e}")
            return 0.5
