"""
Aggregation Engine — pure deterministic mathematical operations on Polars DataFrames.

SUM, COUNT, COUNT_DISTINCT, AVG, MIN, MAX, MEDIAN, CUMULATIVE_SUM, RUNNING_TOTAL.
No business logic. No AI. Only algorithms.
"""

from __future__ import annotations

import polars as pl

from config.constants import AggregationType
from config.logging import get_logger

logger = get_logger(__name__)


def aggregate(
    df: pl.DataFrame,
    measure_field: str,
    aggregation: AggregationType,
    group_by: list[str] | None = None,
) -> pl.DataFrame:
    """Perform an aggregation operation on a DataFrame.

    Args:
        df: Input Polars DataFrame.
        measure_field: Field to aggregate.
        aggregation: Aggregation function.
        group_by: Optional grouping fields.

    Returns:
        Aggregated DataFrame.
    """
    if df.is_empty():
        return df

    # Ensure measure field is numeric
    if measure_field in df.columns:
        df = df.with_columns(pl.col(measure_field).cast(pl.Float64, strict=False))

    agg_expr = _get_agg_expression(measure_field, aggregation)

    if group_by:
        valid_groups = [g for g in group_by if g in df.columns]
        if valid_groups:
            result = df.group_by(valid_groups).agg(agg_expr)
            logger.debug("Grouped aggregation", groups=valid_groups, agg=aggregation.value)
            return result

    # Global aggregation (no grouping)
    result = df.select(agg_expr)
    logger.debug("Global aggregation", agg=aggregation.value)
    return result


def _get_agg_expression(
    field: str, aggregation: AggregationType
) -> pl.Expr:
    """Get the Polars aggregation expression."""
    match aggregation:
        case AggregationType.SUM:
            return pl.col(field).sum().alias(field)
        case AggregationType.COUNT:
            return pl.col(field).count().alias(f"{field}_count")
        case AggregationType.COUNT_DISTINCT:
            return pl.col(field).n_unique().alias(f"{field}_distinct")
        case AggregationType.AVG:
            return pl.col(field).mean().alias(field)
        case AggregationType.MIN:
            return pl.col(field).min().alias(field)
        case AggregationType.MAX:
            return pl.col(field).max().alias(field)
        case AggregationType.MEDIAN:
            return pl.col(field).median().alias(field)
        case _:
            return pl.col(field).sum().alias(field)


def cumulative_sum(
    df: pl.DataFrame,
    measure_field: str,
    sort_field: str | None = None,
) -> pl.DataFrame:
    """Calculate cumulative sum.

    Args:
        df: Input DataFrame.
        measure_field: Field to accumulate.
        sort_field: Field to sort by before accumulating.

    Returns:
        DataFrame with cumulative sum column added.
    """
    if sort_field and sort_field in df.columns:
        df = df.sort(sort_field)

    return df.with_columns(
        pl.col(measure_field).cum_sum().alias(f"{measure_field}_cumulative")
    )
