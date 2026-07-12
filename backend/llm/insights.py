"""
LLM Insights — generates professional business responses.

Second and final LLM touchpoint. Converts structured analytical
results into executive-quality business language.
"""

from __future__ import annotations

from typing import Any

from config.logging import get_logger
from llm.client import LLMClient
from llm.prompts.response_prompt import build_response_prompt

logger = get_logger(__name__)


class InsightGenerator:
    """Generates professional NL responses from structured analytics.

    Must NEVER receive raw SAP data or DataFrames — only
    summarized analytical outputs.
    """

    def __init__(self, llm_client: LLMClient) -> None:
        self._llm = llm_client

    async def generate(
        self,
        analytical_results: dict[str, Any],
        operation: str = "",
        query: str = "",
    ) -> str:
        """Generate a professional business response.

        Args:
            analytical_results: Summarized analytical output.
            operation: The analytical operation performed.
            query: Original user query.

        Returns:
            Professional natural language response.
        """
        if not self._llm.is_available:
            return self._format_fallback(analytical_results)

        try:
            system_prompt, user_message = build_response_prompt(
                analytical_results, operation, query
            )

            response = await self._llm.chat(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,
            )

            logger.info("Business insight generated", length=len(response))
            return response

        except Exception as e:
            logger.error("Insight generation failed", error=str(e))
            return self._format_fallback(analytical_results)

    def _format_fallback(self, results: dict[str, Any]) -> str:
        """Fallback formatting when LLM is unavailable.

        Args:
            results: Analytical results dict.

        Returns:
            Basic formatted summary.
        """
        parts: list[str] = []

        if "metric" in results:
            parts.append(f"Metric: {results['metric']}")
        if "value" in results:
            if "currency" in results:
                parts.append(f"Value: {results['value']} {results['currency']}")
            else:
                parts.append(f"Value: {results['value']}")
        if "period" in results:
            parts.append(f"Period: {results['period']}")
        if "growth" in results:
            parts.append(f"Growth: {results['growth']}%")
        if "top_items" in results and isinstance(results["top_items"], list):
            top = results["top_items"][:5]
            parts.append("Top items: " + ", ".join(str(i) for i in top))

        if not parts:
            import json
            return f"Analysis results: {json.dumps(results, default=str)}"

        return ". ".join(parts) + "."
