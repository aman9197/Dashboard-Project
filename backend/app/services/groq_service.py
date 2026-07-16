import logging
from typing import Any, Dict, List, Optional
from groq import Groq
from app.config import settings

logger = logging.getLogger(__name__)

class GroqService:
    def __init__(self) -> None:
        self.api_key = settings.groq_api_key
        self._client = None

    @property
    def client(self) -> Groq:
        if not self._client:
            if not self.api_key:
                logger.warning("GROQ_API_KEY is not configured in settings.")
                raise ValueError("GROQ_API_KEY is not configured.")
            self._client = Groq(api_key=self.api_key)
        return self._client

    def generate_chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "llama-3.1-70b-versatile",
        response_format: Optional[Dict[str, Any]] = None,
        temperature: float = 0.2,
    ) -> str:
        """
        Generates chat completion using Groq LRM.
        """
        try:
            kwargs = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
            }
            if response_format:
                kwargs["response_format"] = response_format

            completion = self.client.chat.completions.create(**kwargs)
            return completion.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"Error during Groq API completion: {e}")
            raise

    def test_connection(self) -> bool:
        """
        Performs a minimal completion to verify API key validity.
        """
        try:
            messages = [{"role": "user", "content": "Ping"}]
            # Using the fast/cheap model for validation test
            response = self.generate_chat_completion(
                messages, model="llama-3.1-8b-instant", temperature=0.0
            )
            return len(response) > 0
        except Exception as e:
            logger.error(f"Groq API connection check failed: {e}")
            return False

groq_service = GroqService()
