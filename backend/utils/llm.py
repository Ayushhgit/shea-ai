"""
Centralized Groq LLM client with retry logic and structured JSON output.
"""
import os
import json
import logging
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("shea.llm")

# ── Model config ─────────────────────────────────────────────────────
DEFAULT_MODEL = "llama3-8b-8192"
FALLBACK_MODEL = "mixtral-8x7b-32768"


class LLMClient:
    def __init__(self):
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            logger.warning("GROQ_API_KEY not set – LLM calls will fall back to deterministic defaults.")
        self.client = AsyncGroq(api_key=api_key or "placeholder")
        self.model = DEFAULT_MODEL
        self._has_key = bool(api_key)

    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        retries: int = 2,
    ) -> dict:
        """Call Groq with json_object response format. Retries on transient errors."""
        if not self._has_key:
            logger.warning("No GROQ_API_KEY — returning empty dict for generate_json")
            return {}

        last_error = None
        for attempt in range(retries + 1):
            try:
                response = await self.client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                f"{system_prompt}\n\n"
                                "IMPORTANT: You must respond ONLY with a valid JSON object. "
                                "No markdown fences, no explanation — pure JSON."
                            ),
                        },
                        {"role": "user", "content": user_prompt},
                    ],
                    model=self.model,
                    temperature=temperature,
                    response_format={"type": "json_object"},
                    max_tokens=2048,
                )
                content = response.choices[0].message.content
                return json.loads(content)
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse error (attempt {attempt + 1}): {e}")
                last_error = e
            except Exception as e:
                logger.error(f"Groq API error (attempt {attempt + 1}): {e}")
                last_error = e

        return {"error": str(last_error), "status": "llm_failed"}

    async def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
    ) -> str:
        if not self._has_key:
            return "LLM unavailable — no API key configured."
        try:
            response = await self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                model=self.model,
                temperature=temperature,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Groq text API error: {e}")
            return f"[LLM Error] {e}"


llm_client = LLMClient()
