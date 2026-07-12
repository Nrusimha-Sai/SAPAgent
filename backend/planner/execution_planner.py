"""
Execution Planner — converts QueryPlan into executable ExecutionPlan.

Generates optimized SAP requests with $select, $filter, $orderby, $top.
Minimizes network traffic. No analytics, no LLM.
"""

from __future__ import annotations

from config.constants import DEFAULT_TOP_LIMIT, SortDirection
from config.logging import get_logger
from metadata.registry import MetadataRegistry
from planner.models import ExecutionPlan, ExecutionStep, QueryPlan
from utils.datetime import resolve_period, to_odata_date

logger = get_logger(__name__)


class ExecutionPlanner:
    """Converts QueryPlan into optimized ExecutionPlan.

    Generates SAP OData request parameters, pushing as much
    filtering and sorting to SAP as possible.
    """

    def __init__(self, metadata_registry: MetadataRegistry) -> None:
        self._metadata = metadata_registry

    def plan(self, query_plan: QueryPlan) -> ExecutionPlan:
        """Generate an ExecutionPlan from a QueryPlan.

        Args:
            query_plan: The analytical query plan.

        Returns:
            ExecutionPlan with one or more steps.
        """
        logger.info(
            "Generating execution plan",
            entity=query_plan.entity,
            operation=query_plan.operation.value,
        )

        steps: list[ExecutionStep] = []
        analytics_ops: list[str] = []

        # Determine required fields
        select_fields = self._resolve_select_fields(query_plan)

        # Build filter expressions
        filters = self._build_filters(query_plan)

        # Build order_by
        order_by = self._build_order_by(query_plan)

        # Determine top limit
        top = self._resolve_top(query_plan)

        # Determine tool
        tool = self._resolve_tool(query_plan)

        # Resolve entity set
        entity_set = self._resolve_entity_set(query_plan.entity)

        # Step 1: Primary data fetch
        steps.append(
            ExecutionStep(
                step_id=1,
                tool=tool,
                entity_set=entity_set,
                select_fields=select_fields,
                filter_expressions=filters,
                order_by=order_by,
                top=top,
                label=f"Fetch {query_plan.entity} data",
            )
        )

        # For comparison: add second step for comparison period
        if query_plan.requires_comparison and query_plan.comparison_period:
            comp_filters = self._build_filters(
                query_plan, use_comparison_period=True
            )
            steps.append(
                ExecutionStep(
                    step_id=2,
                    tool=tool,
                    entity_set=entity_set,
                    select_fields=select_fields,
                    filter_expressions=comp_filters,
                    order_by=order_by,
                    top=top,
                    label=f"Fetch {query_plan.entity} comparison data",
                )
            )

        # Determine analytics operations
        analytics_ops = self._determine_analytics(query_plan)

        # Determine domain
        try:
            entity = self._metadata.get_entity(query_plan.entity)
            domain = entity.domain
        except Exception:
            domain = "sales"

        plan = ExecutionPlan(
            steps=steps,
            analytics_operations=analytics_ops,
            query_plan=query_plan,
            domain=domain,
            description=self._describe_plan(query_plan),
        )

        logger.info(
            "Execution plan generated",
            steps=len(steps),
            analytics_ops=analytics_ops,
        )

        return plan

    def _resolve_select_fields(self, plan: QueryPlan) -> list[str]:
        """Determine the minimal set of fields to request."""
        fields: set[str] = set()

        if plan.measure_field:
            fields.add(plan.measure_field)

        if plan.dimension_field:
            fields.add(plan.dimension_field)

        if plan.time_field:
            fields.add(plan.time_field)

        for f in plan.group_by:
            fields.add(f)

        for f in plan.additional_fields:
            fields.add(f)

        # Always include primary key
        try:
            keys = self._metadata.get_primary_key(plan.entity)
            for k in keys:
                fields.add(k)
        except Exception:
            pass

        return sorted(fields) if fields else []

    def _build_filters(
        self,
        plan: QueryPlan,
        use_comparison_period: bool = False,
    ) -> list[str]:
        """Build OData filter expressions."""
        filters: list[str] = []

        # Time filter
        period = (
            plan.comparison_period if use_comparison_period else plan.period
        )
        if period and plan.time_field:
            try:
                date_range = resolve_period(period)
                start = to_odata_date(date_range.start)
                end = to_odata_date(date_range.end)
                filters.append(f"{plan.time_field} ge {start}")
                filters.append(f"{plan.time_field} le {end}")
            except ValueError:
                pass

        # Additional filters from intent
        for key, value in plan.filters.items():
            if key == "exact_date":
                if plan.time_field:
                    filters.append(f"{plan.time_field} eq {value}")
                continue
            if isinstance(value, str):
                filters.append(f"{key} eq '{value}'")
            elif isinstance(value, (int, float)):
                filters.append(f"{key} eq {value}")

        return filters

    def _build_order_by(self, plan: QueryPlan) -> list[str]:
        """Build order-by clauses."""
        if plan.sort_field:
            direction = plan.sort_direction.value
            return [f"{plan.sort_field} {direction}"]
        return []

    def _resolve_top(self, plan: QueryPlan) -> int:
        """Determine the $top limit."""
        if plan.limit and plan.limit <= DEFAULT_TOP_LIMIT:
            # For ranking, fetch more than limit for accurate aggregation
            return min(plan.limit * 50, DEFAULT_TOP_LIMIT)
        return DEFAULT_TOP_LIMIT

    def _resolve_tool(self, plan: QueryPlan) -> str:
        """Determine which tool handles this entity."""
        try:
            entity = self._metadata.get_entity(plan.entity)
            if entity.domain == "purchase":
                return "purchase_tool"
        except Exception:
            pass
        return "sales_tool"

    def _resolve_entity_set(self, entity_name: str) -> str:
        """Resolve entity name to OData EntitySet name."""
        try:
            entity = self._metadata.get_entity(entity_name)
            return entity.entity_set
        except Exception:
            return entity_name

    def _determine_analytics(self, plan: QueryPlan) -> list[str]:
        """Determine which analytics operations to run."""
        ops: list[str] = []

        if plan.aggregation:
            ops.append(f"aggregate_{plan.aggregation.value}")
        if plan.group_by:
            ops.append("group_by")
        if plan.operation.value in ("top_n", "bottom_n", "rank"):
            ops.append("ranking")
        if plan.operation.value == "trend":
            ops.append("trend")
        if plan.operation.value in ("compare_period", "compare_entities"):
            ops.append("comparison")
        if plan.operation.value in ("contribution", "pareto"):
            ops.append("contribution")
        if plan.operation.value == "root_cause":
            ops.append("root_cause")
        if plan.operation.value == "kpi":
            ops.append("kpi")

        return ops

    def _describe_plan(self, plan: QueryPlan) -> str:
        """Generate a human-readable description of the plan."""
        parts = [f"{plan.operation.value} on {plan.entity}"]
        if plan.measure_field:
            parts.append(f"measure={plan.measure_field}")
        if plan.dimension_field:
            parts.append(f"dimension={plan.dimension_field}")
        if plan.period:
            parts.append(f"period={plan.period.value}")
        return ", ".join(parts)
