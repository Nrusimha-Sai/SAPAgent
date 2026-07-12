"""
Query Planner — transforms StructuredIntent into QueryPlan.

Pure deterministic Python. No LLM. Resolves business names to SAP
fields via metadata registries and determines the analytical plan.
"""

from __future__ import annotations

from config.constants import (
    AggregationType,
    AnalyticalOperation,
    FieldCategory,
    SortDirection,
    TimePeriod,
    TrendGranularity,
)
from config.logging import get_logger
from metadata.capability_registry import CapabilityRegistry
from metadata.registry import MetadataRegistry
from planner.models import QueryPlan, StructuredIntent
from utils.exceptions import QueryPlanError

logger = get_logger(__name__)

# Map intent operations to AnalyticalOperation enums
_OPERATION_MAP: dict[str, AnalyticalOperation] = {
    "sum": AnalyticalOperation.SUM,
    "count": AnalyticalOperation.COUNT,
    "avg": AnalyticalOperation.AVG,
    "min": AnalyticalOperation.MIN,
    "max": AnalyticalOperation.MAX,
    "top_n": AnalyticalOperation.TOP_N,
    "bottom_n": AnalyticalOperation.BOTTOM_N,
    "rank": AnalyticalOperation.RANK,
    "trend": AnalyticalOperation.TREND,
    "compare_period": AnalyticalOperation.COMPARE_PERIOD,
    "compare_entities": AnalyticalOperation.COMPARE_ENTITIES,
    "contribution": AnalyticalOperation.CONTRIBUTION,
    "pareto": AnalyticalOperation.PARETO,
    "kpi": AnalyticalOperation.KPI,
    "root_cause": AnalyticalOperation.ROOT_CAUSE,
    "retrieve": AnalyticalOperation.RETRIEVE,
    "group_by": AnalyticalOperation.GROUP_BY,
}

_PERIOD_MAP: dict[str, TimePeriod] = {p.value: p for p in TimePeriod}
_GRANULARITY_MAP: dict[str, TrendGranularity] = {g.value: g for g in TrendGranularity}


class QueryPlanner:
    """Transforms StructuredIntent into a QueryPlan.

    Resolves business names to SAP fields using the metadata registries.
    Generates an analytical plan without touching SAP or LLM.

    Must NEVER:
    - Call the LLM
    - Query SAP
    - Perform analytics
    """

    def __init__(
        self,
        metadata_registry: MetadataRegistry,
        capability_registry: CapabilityRegistry,
    ) -> None:
        self._metadata = metadata_registry
        self._capabilities = capability_registry

    def plan(self, intent: StructuredIntent) -> QueryPlan:
        """Generate a QueryPlan from a StructuredIntent.

        Args:
            intent: Structured intent from the Intent Parser.

        Returns:
            QueryPlan ready for execution planning.

        Raises:
            QueryPlanError: If the intent cannot be satisfied.
        """
        logger.info(
            "Planning query",
            domain=intent.domain,
            operation=intent.operation,
            metric=intent.metric,
        )

        # 1. Resolve operation
        operation = _OPERATION_MAP.get(intent.operation)
        if operation is None:
            raise QueryPlanError(
                f"Unknown operation: {intent.operation}",
                context={"operation": intent.operation},
            )

        # 2. Resolve primary entity (initial guess based on domain)
        entity_name = self._resolve_entity(intent)

        # 3. Resolve measure field and update entity if needed
        measure_field = None
        if intent.metric:
            measure_result = self._metadata.resolve_business_name(intent.metric, intent.domain)
            if measure_result:
                measure_entity, measure_field = measure_result
                if measure_entity != entity_name:
                    logger.debug(f"Switching entity from {entity_name} to {measure_entity} based on measure")
                    entity_name = measure_entity
            else:
                measure_field = self._resolve_measure_fallback(intent.metric, intent.domain)

        # 4. Resolve dimension field and update entity if needed
        dimension_field = None
        if intent.dimension:
            dimension_result = self._metadata.resolve_business_name(intent.dimension, intent.domain)
            if dimension_result:
                dim_entity, dimension_field = dimension_result
                # Dimension dictates the grain, so we prefer the dimension's entity
                # over the measure's entity if they differ (e.g., SalesOrderItem over SalesOrder)
                if dim_entity != entity_name:
                    logger.debug(f"Switching entity from {entity_name} to {dim_entity} based on dimension")
                    entity_name = dim_entity
                    
                    # Since we changed the entity grain, the previously resolved measure 
                    # might not exist on this new entity (e.g. TotalNetAmount vs NetAmount).
                    # Let's try to re-resolve the metric on the new entity.
                    if intent.metric:
                        new_measure = self._resolve_measure_fallback(intent.metric, intent.domain, entity_name)
                        if new_measure:
                            measure_field = new_measure
                            logger.debug(f"Re-resolved measure to {measure_field} for new entity {entity_name}")
            else:
                dimension_field = self._resolve_dimension_fallback(intent.dimension, intent.domain)

        # 5. Resolve time field
        time_field = self._resolve_time_field(entity_name)

        # 6. Build group_by
        group_by: list[str] = []
        if dimension_field:
            group_by.append(dimension_field)

        # 7. Resolve period
        period = _PERIOD_MAP.get(intent.period) if intent.period else None
        comparison_period = (
            _PERIOD_MAP.get(intent.comparison_period)
            if intent.comparison_period
            else None
        )

        # 8. Determine aggregation
        aggregation = self._resolve_aggregation(operation, intent)

        # 9. Sort
        sort_field = measure_field
        sort_direction = (
            SortDirection.ASC
            if intent.sort_direction == "asc"
            else SortDirection.DESC
        )

        # 10. Granularity
        granularity = (
            _GRANULARITY_MAP.get(intent.granularity)
            if intent.granularity
            else None
        )

        # 11. Check if comparison is needed
        requires_comparison = operation in (
            AnalyticalOperation.COMPARE_PERIOD,
            AnalyticalOperation.ROOT_CAUSE,
        )
        if requires_comparison and not comparison_period and period:
            # Auto-resolve comparison period
            comparison_period = self._auto_comparison_period(period)

        # 12. Include currency field when a financial measure is being used
        #     and map any 'currency' filter to the actual SAP field name.
        additional_fields: list[str] = []
        currency_field = self._resolve_currency_field(entity_name)
        
        if currency_field:
            if measure_field:
                additional_fields.append(currency_field)
            
            # Map generic "currency" filter to actual field name
            if "currency" in intent.filters:
                intent.filters[currency_field] = intent.filters.pop("currency")
        elif "currency" in intent.filters:
            # Remove to prevent OData error if entity has no currency field
            intent.filters.pop("currency")

        plan = QueryPlan(
            entity=entity_name,
            measure_field=measure_field,
            dimension_field=dimension_field,
            time_field=time_field,
            aggregation=aggregation,
            group_by=group_by,
            sort_field=sort_field,
            sort_direction=sort_direction,
            limit=intent.limit,
            period=period,
            comparison_period=comparison_period,
            filters=intent.filters,
            operation=operation,
            trend_granularity=granularity,
            additional_fields=additional_fields,
            requires_comparison=requires_comparison,
        )

        logger.info(
            "Query plan generated",
            entity=plan.entity,
            operation=plan.operation.value,
            measure=plan.measure_field,
            dimension=plan.dimension_field,
        )

        return plan

    def _resolve_entity(self, intent: StructuredIntent) -> str:
        """Resolve the primary entity for the domain."""
        entity = self._metadata.find_entity_for_domain(intent.domain)
        if entity:
            return entity.name

        # Fallback: try to find entity matching the metric
        if intent.metric:
            result = self._metadata.resolve_business_name(
                intent.metric, intent.domain
            )
            if result:
                return result[0]

        raise QueryPlanError(
            f"No entity found for domain '{intent.domain}'",
            context={"domain": intent.domain},
        )

    def _resolve_measure_fallback(self, metric: str, domain: str, entity_name: str | None = None) -> str | None:
        """Fallback: Try direct field lookup across domain entities."""
        entities = [self._metadata.get_entity(entity_name)] if entity_name else self._metadata.get_entities_by_domain(domain)
        for entity in entities:
            for field in entity.fields.values():
                if field.category == FieldCategory.MEASURE:
                    if metric.lower() in field.name.lower():
                        return field.name

        logger.warning("Could not resolve measure", metric=metric, domain=domain)
        return None

    def _resolve_dimension_fallback(self, dimension: str, domain: str) -> str | None:
        """Fallback: Try direct field lookup across domain entities."""
        for entity in self._metadata.get_entities_by_domain(domain):
            for field in entity.fields.values():
                if field.category in (FieldCategory.DIMENSION, FieldCategory.STATUS):
                    if dimension.lower() in field.name.lower():
                        return field.name

        logger.warning("Could not resolve dimension", dimension=dimension, domain=domain)
        return None

    def _resolve_time_field(self, entity_name: str) -> str | None:
        """Find the primary time dimension for an entity."""
        try:
            entity = self._metadata.get_entity(entity_name)
            time_fields = entity.get_time_dimensions()
            if time_fields:
                # Prefer fields with "Date" in the name
                for f in time_fields:
                    if "Date" in f.name and "Change" not in f.name and "Last" not in f.name:
                        return f.name
                return time_fields[0].name
        except Exception:
            pass
        return None

    def _resolve_aggregation(
        self, operation: AnalyticalOperation, intent: StructuredIntent
    ) -> AggregationType | None:
        """Determine the aggregation type for an operation."""
        match operation:
            case AnalyticalOperation.SUM | AnalyticalOperation.KPI:
                return AggregationType.SUM
            case AnalyticalOperation.COUNT:
                return AggregationType.COUNT
            case AnalyticalOperation.AVG:
                return AggregationType.AVG
            case AnalyticalOperation.MIN:
                return AggregationType.MIN
            case AnalyticalOperation.MAX:
                return AggregationType.MAX
            case (
                AnalyticalOperation.TOP_N
                | AnalyticalOperation.BOTTOM_N
                | AnalyticalOperation.RANK
                | AnalyticalOperation.CONTRIBUTION
                | AnalyticalOperation.PARETO
                | AnalyticalOperation.COMPARE_PERIOD
                | AnalyticalOperation.ROOT_CAUSE
                | AnalyticalOperation.TREND
            ):
                return AggregationType.SUM
            case _:
                return None

    def _auto_comparison_period(self, period: TimePeriod) -> TimePeriod:
        """Auto-resolve the comparison period from the current period."""
        match period:
            case TimePeriod.THIS_MONTH:
                return TimePeriod.LAST_MONTH
            case TimePeriod.THIS_QUARTER:
                return TimePeriod.LAST_QUARTER
            case TimePeriod.THIS_YEAR:
                return TimePeriod.LAST_YEAR
            case TimePeriod.THIS_WEEK:
                return TimePeriod.LAST_WEEK
            case _:
                return TimePeriod.LAST_MONTH

    def _resolve_currency_field(self, entity_name: str) -> str | None:
        """Find the currency code field for an entity.

        SAP entities typically store currency in TransactionCurrency,
        DocumentCurrency, or Currency fields. This method looks for
        the best match in order of preference.

        Args:
            entity_name: Entity name to look up.

        Returns:
            The currency field name, or None if not found.
        """
        # Preferred field names in order of specificity
        currency_candidates = [
            "TransactionCurrency",
            "DocumentCurrency",
            "Currency",
        ]
        try:
            entity = self._metadata.get_entity(entity_name)
            for candidate in currency_candidates:
                if candidate in entity.fields:
                    return candidate
        except Exception:
            pass
        return None

