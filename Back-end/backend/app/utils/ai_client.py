"""
AI service client to call external AI microservice
Author: AI Integration Module
"""

import httpx
from typing import List, Optional
import os


class AIServiceClient:
    """
    client to call AI microservice endpoints for summarization and question generation
    """
    
    def __init__(self, base_url: Optional[str] = None):
        # default AI service URL (can be overridden by environment variable)
        self.base_url = base_url or os.getenv("AI_SERVICE_URL", "http://localhost:18002")
        self.timeout = 60.0  # ai models can be slow on CPU
        
    def _build_reflection_text(self, journal) -> str:
        """
        build a complete reflection text from journal fields for AI processing
        """
        parts = []
        
        # case summary
        if journal.case_summary:
            parts.append(f"Case Summary:\n{journal.case_summary}")
        
        # self evaluation
        if journal.self_eval_good:
            parts.append(f"\nWhat went well:\n{journal.self_eval_good}")
        
        if journal.self_eval_improve:
            parts.append(f"\nWhat could be improved:\n{journal.self_eval_improve}")
        
        # concluding comments
        if journal.concluding_comments:
            parts.append(f"\nConcluding comments:\n{journal.concluding_comments}")
        
        return "\n".join(parts)
    
    async def generate_summary(self, journal, max_words: int = 160) -> Optional[str]:
        """
        call /ai/summarize endpoint to generate a summary
        
        Args:
            journal: Journal model instance
            max_words: maximum number of words in summary (default 160)
        
        Returns:
            summary text or None if error occurs
        """
        reflection_text = self._build_reflection_text(journal)
        
        if not reflection_text.strip():
            return None
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/ai/summarize",
                    json={"text": reflection_text, "max_words": max_words}
                )
                response.raise_for_status()
                data = response.json()
                return data.get("summary")
        except Exception as e:
            print(f"[AIClient] Error calling summarize endpoint: {repr(e)}", flush=True)
            return None
    
    async def generate_questions(self, journal) -> List[str]:
        """
        call /ai/questions endpoint to generate reflective questions
        
        Args:
            journal: Journal model instance
        
        Returns:
            list of question strings, or empty list if error occurs
        """
        reflection_text = self._build_reflection_text(journal)
        
        if not reflection_text.strip():
            return []
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/ai/questions",
                    json={"text": reflection_text}
                )
                response.raise_for_status()
                data = response.json()
                return data.get("questions", [])
        except Exception as e:
            print(f"[AIClient] Error calling questions endpoint: {repr(e)}", flush=True)
            return []


# singleton instance
ai_client = AIServiceClient()

