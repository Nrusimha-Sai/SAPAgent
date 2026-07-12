"""
LLM Client — thin async wrapper around OpenAI SDK.

Handles API communication, token tracking, and retry logic.
This module is ONLY called from the Intent Parser and Response Generator.
It must NEVER be called from analytics, SAP, or planner modules.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

import openai

from config.logging import get_logger
from config.settings import LLMSettings
from utils.exceptions import LLMConnectionError, LLMRateLimitError, LLMResponseError

logger = get_logger(__name__)


class LLMClient:
    """Async LLM client for intent parsing and response generation.

    Only two use cases:
    1. Intent extraction (low temperature, deterministic)
    2. Response generation (slightly creative)
    """

    def __init__(self, settings: LLMSettings) -> None:
        self._settings = settings
        self._client: openai.AsyncOpenAI | None = None
        self._total_tokens_used: int = 0

    def initialize(self) -> None:
        """Initialize the OpenAI client."""
        if not self._settings.api_key:
            logger.warning("LLM API key not configured — LLM features disabled")
            return
        kwargs = {
            "api_key": self._settings.api_key,
            "timeout": self._settings.timeout,
            "max_retries": self._settings.retry_count,
        }
        
        # Support Gemini API keys via OpenAI compatibility endpoint
        if self._settings.model.startswith("gemini"):
            kwargs["base_url"] = "https://generativelanguage.googleapis.com/v1beta/openai/"

        self._client = openai.AsyncOpenAI(**kwargs)
        logger.info(
            "LLM client initialized", 
            model=self._settings.model, 
            api_key_loaded=self._settings.api_key
        )

    @property
    def is_available(self) -> bool:
        """Whether the LLM client is configured and available."""
        return self._client is not None

    @property
    def total_tokens_used(self) -> int:
        """Total tokens consumed across all requests."""
        return self._total_tokens_used

    async def check_health(self) -> str:
        """Verify the LLM API is reachable and correctly authenticated.
        
        Returns:
            "healthy" if successful, or an error message if failed.
        """
        if not self._client:
            return "not_configured"
        try:
            # A minimal request to verify auth and model access
            await self._client.chat.completions.create(
                model=self._settings.model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=1
            )
            return "healthy"
        except Exception as e:
            logger.error("LLM health check failed", error=str(e))
            return f"error: {str(e)}"

    async def chat(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> str:
        """Send a chat completion request to the LLM.

        Args:
            system_prompt: System-level instructions.
            user_message: User message / query.
            temperature: Override temperature (uses default if None).
            max_tokens: Override max tokens.
            response_format: Optional JSON response format specification.

        Returns:
            LLM response text.

        Raises:
            LLMConnectionError: If the API is unavailable.
            LLMRateLimitError: If rate limited.
            LLMResponseError: If the response is invalid.
        """
        if not self._client:
            raise LLMConnectionError(
                "LLM client not initialized. Check API key configuration."
            )

        kwargs: dict[str, Any] = {
            "model": self._settings.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": temperature or self._settings.temperature,
            "max_tokens": max_tokens or self._settings.max_tokens,
        }

        if response_format:
            kwargs["response_format"] = response_format

        max_attempts = self._settings.retry_count + 1
        for attempt in range(max_attempts):
            try:
                response = await self._client.chat.completions.create(**kwargs)

                # Track tokens
                if response.usage:
                    self._total_tokens_used += response.usage.total_tokens
                    logger.debug(
                        "LLM tokens used",
                        prompt=response.usage.prompt_tokens,
                        completion=response.usage.completion_tokens,
                        total=response.usage.total_tokens,
                    )

                content = response.choices[0].message.content
                if content is None:
                    raise LLMResponseError("LLM returned empty response")

                return content.strip()

            except (openai.RateLimitError, openai.APIError) as e:
                is_rate_limit = isinstance(e, openai.RateLimitError) or (hasattr(e, "status_code") and e.status_code == 429)
                if is_rate_limit and attempt < max_attempts - 1:
                    logger.warning(f"LLM rate limit hit. Retrying in 16s... (Attempt {attempt + 1}/{max_attempts})")
                    await asyncio.sleep(16)
                    continue
                if isinstance(e, openai.RateLimitError):
                    raise LLMRateLimitError(f"LLM rate limit exceeded: {e}") from e
                raise LLMResponseError(f"LLM API error: {e}") from e
            except openai.APIConnectionError as e:
                if attempt < max_attempts - 1:
                    await asyncio.sleep(2)
                    continue
                raise LLMConnectionError(f"LLM API connection error: {e}") from e

    async def chat_json(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float | None = None,
    ) -> dict[str, Any]:
        """Send a chat request expecting JSON response.

        Args:
            system_prompt: System instructions (should ask for JSON).
            user_message: User message.
            temperature: Override temperature.

        Returns:
            Parsed JSON dict.

        Raises:
            LLMResponseError: If response is not valid JSON.
        """
        response_text = await self.chat(
            system_prompt=system_prompt,
            user_message=user_message,
            temperature=temperature,
            response_format={"type": "json_object"},
        )

        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            # Try to extract JSON from markdown code block
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0]
                try:
                    return json.loads(json_str.strip())
                except json.JSONDecodeError:
                    pass
            raise LLMResponseError(
                f"LLM response is not valid JSON: {e}",
                context={"response": response_text[:500]},
            ) from e

    async def chat_structured(
        self,
        system_prompt: str,
        user_message: str,
        response_model: Any,
        temperature: float | None = None,
    ) -> Any:
        """Send a chat request expecting a specific Pydantic model response.

        Args:
            system_prompt: System instructions.
            user_message: User message.
            response_model: Pydantic model class.
            temperature: Override temperature.

        Returns:
            An instance of the response_model.
        """
        if not self._client:
            raise LLMConnectionError("LLM client not initialized.")

        kwargs: dict[str, Any] = {
            "model": self._settings.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": temperature or self._settings.temperature,
            "max_tokens": self._settings.max_tokens,
            "response_format": response_model,
        }

        max_attempts = self._settings.retry_count + 1
        for attempt in range(max_attempts):
            try:
                response = await self._client.beta.chat.completions.parse(**kwargs)
                
                if response.usage:
                    self._total_tokens_used += response.usage.total_tokens
                    logger.debug(
                        "LLM tokens used (structured)",
                        prompt=response.usage.prompt_tokens,
                        completion=response.usage.completion_tokens,
                        total=response.usage.total_tokens,
                    )
                
                parsed = response.choices[0].message.parsed
                if not parsed:
                    raise LLMResponseError("LLM returned empty structured response")
                return parsed
                
            except (openai.RateLimitError, openai.APIError) as e:
                is_rate_limit = isinstance(e, openai.RateLimitError) or (hasattr(e, "status_code") and e.status_code == 429)
                if is_rate_limit and attempt < max_attempts - 1:
                    logger.warning(f"LLM rate limit hit. Retrying in 16s... (Attempt {attempt + 1}/{max_attempts})")
                    await asyncio.sleep(16)
                    continue
                raise LLMResponseError(f"LLM API/RateLimit error: {e}") from e
            except openai.APIConnectionError as e:
                if attempt < max_attempts - 1:
                    await asyncio.sleep(2)
                    continue
                raise LLMConnectionError(f"LLM API connection error: {e}") from e
            except Exception as e:
                raise LLMResponseError(f"LLM structured parse error: {e}") from e

