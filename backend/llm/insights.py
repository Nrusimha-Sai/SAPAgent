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
    ) -> tuple[str, bool]:
        """Generate a professional business response.

        Args:
            analytical_results: Summarized analytical output.
            operation: The analytical operation performed.
            query: Original user query.

        Returns:
            Tuple of (Professional natural language response, is_fallback boolean).
        """
        if not self._llm.is_available:
            return self._format_fallback(analytical_results), True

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
            return response, False

        except Exception as e:
            logger.error("Insight generation failed", error=str(e))
            return self._format_fallback(analytical_results), True

    def _format_fallback(self, results: dict[str, Any]) -> str:
        """Fallback formatting when LLM is unavailable."""
        parts: list[str] = []

        operation = results.get("operation", "").replace("_", " ").title()
        if operation:
            parts.append(f"Operation: {operation}")

        if "metric" in results:
            parts.append(f"Metric: {results['metric']}")
            
        if "value" in results:
            val_str = str(results['value'])
            if "currency" in results:
                val_str += f" {results['currency']}"
            parts.append(f"Value: {val_str}")
            
        if "period" in results:
            parts.append(f"Period: {results['period']}")
            
        if "growth" in results:
            parts.append(f"Growth: {results['growth']}%")
            
        if "items" in results and isinstance(results["items"], list) and results["items"]:
            top = results["items"][:5]
            item_strs = []
            for item in top:
                dim_val = item.get(results.get("dimension")) if results.get("dimension") else None
                meas_val = item.get(results.get("metric")) if results.get("metric") else None
                
                if dim_val is not None and meas_val is not None:
                    item_strs.append(f"{dim_val} ({meas_val})")
                else:
                    item_strs.append(str(item))
            
            parts.append(f"Top results: {', '.join(item_strs)}")
            
            if "total" in results and results["total"]:
                parts.append(f"Total: {results['total']}")

        if not parts:
            import json
            return f"Analysis results: {json.dumps(results, default=str)}"

        return " | ".join(parts)
