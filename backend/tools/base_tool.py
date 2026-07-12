"""
Base Tool — abstract class for domain tools (Sales, Purchase).

Each tool wraps:
1. SAP data retrieval (via SAP Client)
2. Normalization (via SAPNormalizer)
3. Analytics computation (via Analytics Engine modules)
"""

from __future__ import annotations

import abc
from typing import Any

import polars as pl

from analytics.aggregation import aggregate
from analytics.comparison import compare_periods, compare_entities
from analytics.contribution import pareto_analysis, contribution_analysis
from analytics.filtering import filter_dataframe
from analytics.grouping import group_and_aggregate
from analytics.kpi import calculate_kpi
from analytics.ranking import top_n, bottom_n, add_rank
from analytics.root_cause import analyze_root_cause
from analytics.trends import calculate_trend, summarize_trend
from analytics.explainability import build_explanation
from config.constants import AggregationType, AnalyticalOperation
from config.logging import get_logger
from planner.models import ExecutionStep, QueryPlan
from sap.client import SAPClient
from sap.models import SAPRequest
from sap.normalizer import SAPNormalizer

logger = get_logger(__name__)

# Standard SAP currency field names, checked in order of preference
_CURRENCY_FIELD_CANDIDATES = ("TransactionCurrency", "DocumentCurrency", "Currency")


class BaseTool(abc.ABC):
    """Abstract base class for domain-specific tools.

    Each domain tool (Sales, Purchase) inherits from this
    and implements domain-specific entity resolution.
    """

    def __init__(self, sap_client: SAPClient) -> None:
        self._sap = sap_client
        self._normalizer = SAPNormalizer()

    @abc.abstractmethod
    def get_domain(self) -> str:
        """Return the domain name."""
        ...

    @abc.abstractmethod
    def get_base_url(self) -> str:
        """Return the SAP base URL for this domain."""
        ...

    async def execute(
        self, steps: list[ExecutionStep], query_plan: QueryPlan
    ) -> dict[str, Any]:
        """Execute a plan and return analytical results.

        Args:
            steps: Execution steps (SAP queries).
            query_plan: The analytical query plan.

        Returns:
            Structured analytical results.
        """
        # Fetch data
        dataframes: list[pl.DataFrame] = []
        for step in steps:
            df = await self._fetch_data(step)
            dataframes.append(df)

        if not dataframes or all(df.is_empty() for df in dataframes):
            return {
                "metric": query_plan.measure_field,
                "value": 0,
                "message": "No data found for the specified criteria.",
            }

        primary_df = dataframes[0]
        comparison_df = dataframes[1] if len(dataframes) > 1 else None

        # Run analytics
        result = self._run_analytics(primary_df, comparison_df, query_plan)

        # Attach currency code to financial results
        if query_plan.measure_field:
            currency = self._extract_currency(primary_df)
            if currency:
                result["currency"] = currency

        return result

    async def _fetch_data(self, step: ExecutionStep) -> pl.DataFrame:
        """Fetch data from SAP and normalize."""
        request = SAPRequest(
            base_url=self.get_base_url(),
            entity_set=step.entity_set,
            select=step.select_fields,
            filters=step.filter_expressions,
            order_by=step.order_by,
            top=step.top,
            expand=step.expand,
        )

        response = await self._sap.execute_query(request)

        if not response.success or not response.data:
            logger.warning("No data from SAP", entity=step.entity_set)
            return pl.DataFrame()

        return self._normalizer.normalize(
            response.data, fields=step.select_fields or None
        )

    @staticmethod
    def _extract_currency(df: pl.DataFrame) -> str | None:
        """Extract the dominant currency code from a DataFrame.

        Looks for standard SAP currency columns (TransactionCurrency,
        DocumentCurrency, Currency) and returns the most common value.

        Args:
            df: DataFrame potentially containing a currency column.

        Returns:
            ISO currency code string (e.g. 'USD', 'EUR') or None.
        """
        for field in _CURRENCY_FIELD_CANDIDATES:
            if field in df.columns and not df[field].is_null().all():
                # Return the most frequent non-null currency
                mode = df[field].drop_nulls().mode()
                if len(mode) > 0:
                    return str(mode[0])
        return None

    def _run_analytics(
        self,
        df: pl.DataFrame,
        comparison_df: pl.DataFrame | None,
        plan: QueryPlan,
    ) -> dict[str, Any]:
        """Execute the analytics pipeline."""
        measure = plan.measure_field
        dimension = plan.dimension_field
        time_field = plan.time_field

        # Apply post-retrieval filters
        if plan.filters:
            df = filter_dataframe(df, plan.filters)
            if comparison_df is not None:
                comparison_df = filter_dataframe(comparison_df, plan.filters)

        match plan.operation:
            # ─── KPI ───
            case AnalyticalOperation.KPI:
                if measure:
                    return calculate_kpi(df, plan.operation.value, measure, dimension)
                # Auto-detect: compute KPIs across all numeric columns
                numeric_cols = [c for c in df.columns if df[c].dtype in (pl.Float64, pl.Int64, pl.Float32, pl.Int32)]
                kpi_results: dict[str, Any] = {"operation": "kpi", "record_count": df.height, "kpis": {}}
                for col in numeric_cols[:5]:  # Limit to first 5 numeric columns
                    kpi_results["kpis"][col] = {
                        "sum": float(df[col].sum()),
                        "avg": float(df[col].mean()),
                        "min": float(df[col].min()),
                        "max": float(df[col].max()),
                    }
                return kpi_results

            # ─── Simple Aggregations ───
            case AnalyticalOperation.SUM | AnalyticalOperation.AVG | AnalyticalOperation.MIN | AnalyticalOperation.MAX:
                if measure and plan.aggregation:
                    result_df = aggregate(df, measure, plan.aggregation, plan.group_by or None)
                    if plan.group_by:
                        return self._df_to_result(result_df, measure, dimension)
                    val = result_df.item(0, 0) if not result_df.is_empty() else 0
                    return {"metric": measure, "value": float(val), "operation": plan.operation.value, "record_count": df.height}
                return {"value": df.height, "operation": plan.operation.value}

            # ─── Count ───
            case AnalyticalOperation.COUNT:
                if measure and measure in df.columns:
                    result_df = aggregate(df, measure, plan.aggregation or AggregationType.COUNT, plan.group_by or None)
                    if plan.group_by:
                        return self._df_to_result(result_df, measure, dimension)
                    val = result_df.item(0, 0) if not result_df.is_empty() else 0
                    return {"metric": measure, "value": float(val), "operation": "count", "record_count": df.height}
                # No measure: just count rows
                return {"metric": "record_count", "value": df.height, "operation": "count", "record_count": df.height}

            # ─── Ranking ───
            case AnalyticalOperation.TOP_N:
                if measure and dimension:
                    grouped = group_and_aggregate(df, [dimension], measure, "sum")
                    result = top_n(grouped, measure, plan.limit or 10)
                    return self._df_to_result(result, measure, dimension, operation="top_n")
                return {"value": 0, "message": "Missing measure or dimension for ranking"}

            case AnalyticalOperation.BOTTOM_N:
                if measure and dimension:
                    grouped = group_and_aggregate(df, [dimension], measure, "sum")
                    result = bottom_n(grouped, measure, plan.limit or 10)
                    return self._df_to_result(result, measure, dimension, operation="bottom_n")
                return {"value": 0, "message": "Missing measure or dimension"}

            case AnalyticalOperation.RANK:
                if measure and dimension:
                    grouped = group_and_aggregate(df, [dimension], measure, "sum")
                    result = add_rank(grouped, measure)
                    return self._df_to_result(result, measure, dimension, operation="rank")
                return {"value": 0, "message": "Missing measure or dimension"}

            # ─── Trend ───
            case AnalyticalOperation.TREND:
                if measure and time_field:
                    granularity = plan.trend_granularity.value if plan.trend_granularity else "monthly"
                    trend_df = calculate_trend(df, measure, time_field, granularity)
                    return summarize_trend(trend_df, measure)
                return {"message": "Missing measure or time field for trend"}

            # ─── Comparison ───
            case AnalyticalOperation.COMPARE_PERIOD:
                if measure and comparison_df is not None:
                    return compare_periods(df, comparison_df, measure, dimension)
                return {"message": "Missing comparison data"}

            case AnalyticalOperation.COMPARE_ENTITIES:
                if measure and dimension:
                    grouped = group_and_aggregate(df, [dimension], measure, "sum")
                    return compare_entities(grouped, measure, dimension)
                return {"message": "Missing measure or dimension"}

            # ─── Contribution / Pareto ───
            case AnalyticalOperation.CONTRIBUTION:
                if measure and dimension:
                    grouped = group_and_aggregate(df, [dimension], measure, "sum")
                    result = contribution_analysis(grouped, measure, dimension)
                    return self._df_to_result(result, measure, dimension, operation="contribution")
                return {"message": "Missing measure or dimension"}

            case AnalyticalOperation.PARETO:
                if measure and dimension:
                    grouped = group_and_aggregate(df, [dimension], measure, "sum")
                    return pareto_analysis(grouped, measure, dimension)
                return {"message": "Missing measure or dimension"}

            # ─── Root Cause ───
            case AnalyticalOperation.ROOT_CAUSE:
                if measure and comparison_df is not None:
                    dims = [dimension] if dimension else []
                    # Add other available dimensions
                    for col in df.columns:
                        if col != measure and col not in dims and df[col].dtype == pl.Utf8:
                            dims.append(col)
                    return analyze_root_cause(df, comparison_df, measure, dims[:5])
                return {"message": "Missing comparison data for root cause"}

            # ─── Retrieve ───
            case AnalyticalOperation.RETRIEVE:
                return self._df_to_result(df.head(plan.limit or 50), measure, dimension, operation="retrieve")

            # ─── Group By ───
            case AnalyticalOperation.GROUP_BY:
                if measure and plan.group_by:
                    grouped = group_and_aggregate(df, plan.group_by, measure, "sum")
                    return self._df_to_result(grouped, measure, dimension, operation="group_by")
                return {"message": "Missing measure or group fields"}

            case _:
                return {"value": 0, "message": f"Unknown operation: {plan.operation}"}

    def _df_to_result(
        self, df: pl.DataFrame, measure: str | None, dimension: str | None, operation: str = ""
    ) -> dict[str, Any]:
        """Convert a DataFrame to a structured result dict."""
        if df.is_empty():
            return {"items": [], "total": 0, "operation": operation}

        items = []
        for row in df.iter_rows(named=True):
            items.append(row)

        total = float(df[measure].sum()) if measure and measure in df.columns else df.height
        return {"items": items[:100], "total": total, "record_count": df.height, "operation": operation,
                "metric": measure, "dimension": dimension}
