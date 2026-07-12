"""
Agent Orchestrator — the central coordinator of the platform.

Coordinates the complete analytical pipeline:
1. Intent Parser (LLM) → StructuredIntent
2. Query Planner → QueryPlan
3. Execution Planner → ExecutionPlan
4. Tool Executor → SAP Client → Raw Data
5. Analytics Engine → Structured Results
6. Insight Generator (LLM) → Professional Response

Each step calls only the adjacent layer. No skipping.
"""

from __future__ import annotations

import time
from typing import Any

from agents.context import ContextManager
from analytics.explainability import build_explanation
from api.models.responses import AnalyticalResult, AnalyzeResponse
from config.logging import get_logger
from llm.client import LLMClient
from llm.insights import InsightGenerator
from llm.intent import IntentParser
from metadata.capability_registry import CapabilityRegistry
from metadata.registry import MetadataRegistry
from planner.execution_planner import ExecutionPlanner
from planner.models import ExecutionPlan
from planner.optimizer import ExecutionOptimizer
from planner.query_planner import QueryPlanner
from tools.tool_registry import ToolRegistry

logger = get_logger(__name__)


class AgentOrchestrator:
    """Central orchestrator coordinating the full analytical pipeline.

    This is the single entry point for all analytical requests.
    It coordinates each layer without performing any work itself.
    """

    def __init__(
        self,
        metadata_registry: MetadataRegistry,
        capability_registry: CapabilityRegistry,
        tool_registry: ToolRegistry,
        llm_client: LLMClient,
    ) -> None:
        self._metadata = metadata_registry
        self._capabilities = capability_registry
        self._tools = tool_registry
        self._llm = llm_client

        # Initialize pipeline components
        self._intent_parser = IntentParser(llm_client)
        self._query_planner = QueryPlanner(metadata_registry, capability_registry)
        self._execution_planner = ExecutionPlanner(metadata_registry)
        self._optimizer = ExecutionOptimizer()
        self._insight_generator = InsightGenerator(llm_client)
        self._context_manager = ContextManager()

    async def process(
        self, query: str, session_id: str | None = None
    ) -> AnalyzeResponse:
        """Process an analytical query through the full pipeline.

        Args:
            query: Natural language analytical question.
            session_id: Optional session ID for multi-turn context.

        Returns:
            Complete AnalyzeResponse with insight and metadata.
        """
        start_time = time.perf_counter()

        logger.info("Processing analytical query", query=query, session_id=session_id)

        # Intercept greetings and general conversational queries
        clean_query = query.strip().lower().rstrip("?.!")
        greetings = {"hi", "hello", "hey", "greetings", "good morning", "good afternoon", "good evening", "ping", "help", "who are you", "what can you do", "hello there"}
        if clean_query in greetings or clean_query.startswith(("hello ", "hi ", "hey ")):
            elapsed = time.perf_counter() - start_time
            return AnalyzeResponse(
                success=True,
                data=AnalyticalResult(
                    summary="Hello! I am your SAP Analytical Assistant. I can help you analyze sales and purchase orders, track trends, compare periods, or run root-cause analysis. How can I help you today?",
                    data={"message": "Greeting or general help query handled."},
                    metadata={
                        "domain": "general",
                        "operation": "greeting",
                        "entity": None,
                        "measure": None,
                        "dimension": None,
                        "period": None,
                    },
                ),
                errors=[],
                execution_time=round(elapsed, 4),
            )

        try:
            # 1. Get conversation context
            context = self._context_manager.get_context(session_id)

            # 2. Parse intent (LLM)
            intent = await self._intent_parser.parse(query, context)
            logger.info("Intent parsed", operation=intent.operation, domain=intent.domain)

            # 3. Query planning (deterministic)
            query_plan = self._query_planner.plan(intent)
            logger.info("Query plan generated", entity=query_plan.entity)

            # 4. Execution planning (deterministic)
            execution_plan = self._execution_planner.plan(query_plan)
            execution_plan = self._optimizer.optimize(execution_plan)
            logger.info("Execution plan ready", steps=len(execution_plan.steps))

            # 5. Execute (SAP + Analytics)
            analytical_results = await self._execute_plan(execution_plan)
            logger.info("Analytics complete")

            # 6. Build explanation
            explanation = build_explanation(
                analytical_results,
                operation=intent.operation,
                metric=intent.metric,
                period=intent.period,
            )

            # 7. Generate insight (LLM)
            insight_text, is_fallback = await self._insight_generator.generate(
                analytical_results=analytical_results,
                operation=intent.operation,
                query=query,
            )

            # 8. Update context for multi-turn
            self._context_manager.update_context(session_id, {
                "previous_metric": intent.metric,
                "previous_period": intent.period,
                "previous_domain": intent.domain,
                "previous_dimension": intent.dimension,
                "previous_operation": intent.operation,
            })

            elapsed = time.perf_counter() - start_time

            return AnalyzeResponse(
                success=True,
                data=AnalyticalResult(
                    summary=insight_text,
                    data=analytical_results,
                    metadata={
                        "domain": intent.domain,
                        "operation": intent.operation,
                        "entity": query_plan.entity,
                        "measure": query_plan.measure_field,
                        "dimension": query_plan.dimension_field,
                        "period": intent.period,
                        "llm_fallback": is_fallback,
                    },
                ),
                errors=[],
                execution_time=round(elapsed, 4),
            )

        except Exception as e:
            elapsed = time.perf_counter() - start_time
            logger.error("Pipeline failed", error=str(e), query=query, exc_info=True)
            raise

    async def _execute_plan(self, plan: ExecutionPlan) -> dict[str, Any]:
        """Execute the plan using the appropriate domain tool.

        Args:
            plan: The optimized execution plan.

        Returns:
            Structured analytical results.
        """
        if not plan.steps:
            return {"message": "No execution steps generated"}

        # Get the tool for the first step
        tool_name = plan.steps[0].tool
        tool = self._tools.get_tool(tool_name)

        if tool is None:
            logger.warning("Tool not found, falling back", tool=tool_name)
            tool = self._tools.get_tool("sales_tool")

        if tool is None:
            return {"message": f"No tool available for {tool_name}"}

        return await tool.execute(plan.steps, plan.query_plan)
