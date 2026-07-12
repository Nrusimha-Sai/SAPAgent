"""
Intent Parser — extracts structured intent from natural language.

Uses the LLM to parse user queries into StructuredIntent objects.
Falls back gracefully on parse failure. Validates output against schema.
"""

from __future__ import annotations

import re
from typing import Any

from config.logging import get_logger
from llm.client import LLMClient
from llm.prompts.intent_prompt import build_intent_prompt
from planner.models import StructuredIntent
from utils.exceptions import IntentParseError, LLMError

logger = get_logger(__name__)


class IntentParser:
    """Parses natural language queries into structured analytical intents.

    This is the first of only two LLM touchpoints. The parser
    converts human language into a deterministic StructuredIntent
    that the Query Planner can process.
    """

    def __init__(self, llm_client: LLMClient) -> None:
        self._llm = llm_client

    async def parse(
        self,
        query: str,
        context: dict[str, Any] | None = None,
    ) -> StructuredIntent:
        """Parse a natural language query into a StructuredIntent.

        Args:
            query: User's natural language question.
            context: Optional conversation context from Context Manager.

        Returns:
            StructuredIntent with extracted analytical parameters.

        Raises:
            IntentParseError: If intent extraction fails.
        """
        logger.info("Parsing intent", query=query)

        if not self._llm.is_available:
            # Fallback: attempt basic keyword-based parsing
            logger.warning("LLM not available, using keyword fallback")
            return self._keyword_fallback(query)

        try:
            system_prompt, user_message = build_intent_prompt(query, context)
            intent = await self._llm.chat_structured(
                system_prompt=system_prompt,
                user_message=user_message,
                response_model=StructuredIntent,
                temperature=0.0,  # Deterministic intent extraction
            )
            
            # Ensure raw_query is set
            intent.raw_query = query

            logger.info(
                "Intent parsed",
                domain=intent.domain,
                operation=intent.operation,
                metric=intent.metric,
                dimension=intent.dimension,
            )

            return intent

        except LLMError as e:
            logger.warning("LLM error during intent parsing, falling back to keyword parser", error=str(e), query=query)
            return self._keyword_fallback(query)
        except Exception as e:
            logger.error("Intent parsing failed", error=str(e), query=query)
            raise IntentParseError(
                f"Failed to parse intent from query: {e}",
                context={"query": query},
            ) from e

    def _keyword_fallback(self, query: str) -> StructuredIntent:
        """Keyword-based intent extraction when LLM is unavailable.

        Covers all 17 analytical operations with robust keyword matching.

        Args:
            query: User's natural language question.

        Returns:
            Best-effort StructuredIntent.
        """
        q = query.lower()

        # ─── Determine domain ──────────────────────────────────────────
        domain = "sales"
        if any(kw in q for kw in ("purchase", "vendor", "supplier", "procurement", "spend")):
            domain = "purchase"

        # ─── Determine operation ───────────────────────────────────────
        operation = "sum"  # default

        # KPI detection (check early, before "show" catches it)
        if any(kw in q for kw in ("kpi", "key performance")):
            operation = "kpi"
        # Contribution / Pareto (check before "show" catches it)
        elif any(kw in q for kw in ("contribution", "contribute")):
            operation = "contribution"
        elif any(kw in q for kw in ("pareto", "80%")):
            operation = "pareto"
        # Root cause / explanation
        elif any(kw in q for kw in ("why", "reason", "explain", "cause")):
            operation = "root_cause"
        # Average
        elif any(kw in q for kw in ("average", "avg", "mean")):
            operation = "avg"
        # Count
        elif any(kw in q for kw in ("count", "how many", "number of")):
            operation = "count"
        # Min
        elif any(kw in q for kw in ("minimum", "lowest", "smallest")):
            operation = "min"
        # Max
        elif any(kw in q for kw in ("maximum", "highest", "largest")):
            operation = "max"
        # Compare (check before top/bottom since "compare" takes priority)
        elif any(kw in q for kw in ("compare", "versus", " vs ")):
            if any(kw in q for kw in ("between", "and")):
                operation = "compare_entities"
            else:
                operation = "compare_period"
        # Rank (without top/bottom limit, just "rank X by Y")
        elif "rank" in q and "top" not in q and "bottom" not in q:
            operation = "rank"
        # Top N
        elif "top" in q:
            operation = "top_n"
        # Bottom N
        elif "bottom" in q:
            operation = "bottom_n"
        # Trend
        elif any(kw in q for kw in ("trend", "over time")):
            operation = "trend"
        # Group by
        elif any(kw in q for kw in ("group by", "grouped by", "group ")):
            operation = "group_by"
        # Retrieve / list
        elif any(kw in q for kw in ("retrieve", "show", "list", "display", "find", "get")):
            if any(kw in q for kw in ("order", "orders")):
                operation = "retrieve"

        # ─── Determine metric ─────────────────────────────────────────
        metric = None
        if operation not in ("count", "retrieve", "kpi"):
            # Check for explicit metric mentions
            if any(kw in q for kw in ("quantity", "quantities")):
                metric = "quantity"
            elif any(kw in q for kw in ("sales volume", "order value", "sales amount", "net amount")):
                # Business terms for revenue — check BEFORE default
                metric = "revenue"
            elif any(kw in q for kw in ("purchase spend", "purchase amount", "total spend")):
                metric = "spend"
            else:
                metric = "revenue" if domain == "sales" else "spend"

        # ─── Determine dimension ──────────────────────────────────────
        dimension = None
        if any(kw in q for kw in ("customer", "customers", "buyer")):
            dimension = "customer"
        elif any(kw in q for kw in ("vendor", "vendors", "supplier")):
            dimension = "vendor"
        elif any(kw in q for kw in ("material", "materials")):
            dimension = "material"
        elif any(kw in q for kw in ("product", "products")):
            dimension = "product"
        elif any(kw in q for kw in ("plant", "plants")):
            dimension = "plant"
        elif any(kw in q for kw in ("sales organization", "sales org")):
            dimension = "sales_organization"
        elif any(kw in q for kw in ("purchase organization", "purchase org")):
            dimension = "purchase_organization"

        # ─── Determine period ─────────────────────────────────────────
        period = "this_month"  # default
        if "this week" in q:
            period = "this_week"
        elif "last week" in q:
            period = "last_week"
        elif "last month" in q:
            period = "last_month"
        elif "this quarter" in q:
            period = "this_quarter"
        elif "last quarter" in q:
            period = "last_quarter"
        elif "this year" in q:
            period = "this_year"
        elif "last year" in q:
            period = "last_year"
        elif "today" in q:
            period = "today"
        elif "yesterday" in q:
            period = "yesterday"
        elif "till date" in q or "to date" in q:
            period = "this_year"

        # ─── Determine comparison_period ──────────────────────────────
        comparison_period = None
        if operation in ("compare_period", "root_cause"):
            if "last month" in q:
                comparison_period = "last_month"
            elif "last quarter" in q:
                comparison_period = "last_quarter"
            elif "last year" in q:
                comparison_period = "last_year"
            elif "last week" in q:
                comparison_period = "last_week"
            else:
                # Auto-resolve: compare current with previous
                if period == "this_month":
                    comparison_period = "last_month"
                elif period == "this_quarter":
                    comparison_period = "last_quarter"
                elif period == "this_year":
                    comparison_period = "last_year"
                elif period == "this_week":
                    comparison_period = "last_week"
                else:
                    comparison_period = "last_month"

        # ─── Determine granularity (for trends) ──────────────────────
        granularity = None
        if operation == "trend":
            if "daily" in q or "day" in q:
                granularity = "daily"
            elif "weekly" in q or "week" in q:
                granularity = "weekly"
            elif "quarterly" in q or "quarter" in q:
                granularity = "quarterly"
            elif "yearly" in q or "year" in q:
                granularity = "yearly"
            else:
                granularity = "monthly"
            # For trends, default to this_year if period is this_month
            if period == "this_month":
                period = "this_year"

        # ─── Determine limit ─────────────────────────────────────────
        limit = None
        match = re.search(r"(?:top|bottom)\s+(\d+)", q)
        if match:
            limit = int(match.group(1))
        elif operation == "top_n" and limit is None:
            limit = 10
        elif operation == "bottom_n" and limit is None:
            limit = 10

        # ─── Determine filters ────────────────────────────────────────
        filters: dict[str, Any] = {}
        if "open" in q and operation == "retrieve":
            filters["status"] = "open"
            
        if any(kw in q for kw in ("dollar", "dollars", "usd")):
            filters["currency"] = "USD"
        elif any(kw in q for kw in ("euro", "euros", "eur")):
            filters["currency"] = "EUR"
            
        date_match = re.search(r"(?:on|for)\s+(\d{4}-\d{2}-\d{2})", q)
        if date_match:
            filters["exact_date"] = date_match.group(1)
            period = None

        # ─── Set period to None for retrieve if no explicit period ────
        if operation == "retrieve" and period == "this_month":
            # Don't filter by date for retrieval unless explicitly specified
            has_explicit_period = any(
                kw in q for kw in ("this week", "last week", "this month", "last month",
                                   "this quarter", "last quarter", "this year", "last year",
                                   "today", "yesterday")
            )
            if not has_explicit_period:
                period = None

        return StructuredIntent(
            domain=domain,
            operation=operation,
            metric=metric,
            dimension=dimension,
            period=period,
            comparison_period=comparison_period,
            limit=limit,
            granularity=granularity,
            filters=filters,
            raw_query=query,
        )
