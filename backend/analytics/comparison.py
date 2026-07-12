"""
Comparison Engine — period-over-period and entity comparisons.
"""

from __future__ import annotations

from typing import Any

import polars as pl
from config.logging import get_logger

logger = get_logger(__name__)


def compare_periods(
    current_df: pl.DataFrame,
    previous_df: pl.DataFrame,
    measure_field: str,
    dimension_field: str | None = None,
) -> dict[str, Any]:
    """Compare two periods of data.

    Args:
        current_df: Current period aggregated data.
        previous_df: Previous period aggregated data.
        measure_field: Measure to compare.
        dimension_field: Optional dimension for detailed comparison.

    Returns:
        Comparison results dict.
    """
    current_total = _safe_sum(current_df, measure_field)
    previous_total = _safe_sum(previous_df, measure_field)

    change = current_total - previous_total
    growth_pct = (
        (change / previous_total * 100) if previous_total != 0 else 0.0
    )

    result: dict[str, Any] = {
        "current_value": current_total,
        "previous_value": previous_total,
        "absolute_change": change,
        "growth_percentage": round(growth_pct, 2),
        "direction": "increase" if change > 0 else ("decrease" if change < 0 else "unchanged"),
    }

    # Detailed dimension comparison
    if dimension_field and dimension_field in current_df.columns:
        result["dimension_comparison"] = _dimension_comparison(
            current_df, previous_df, measure_field, dimension_field
        )

    return result


def compare_entities(
    df: pl.DataFrame,
    measure_field: str,
    dimension_field: str,
    entities: list[str] | None = None,
) -> dict[str, Any]:
    """Compare specific entities (customers, vendors, etc.).

    Args:
        df: Aggregated DataFrame with dimension and measure.
        measure_field: Measure field.
        dimension_field: Dimension field to compare across.
        entities: Optional specific entities to compare.

    Returns:
        Comparison results.
    """
    if df.is_empty():
        return {"entities": [], "comparison": []}

    if entities:
        df = df.filter(pl.col(dimension_field).is_in(entities))

    sorted_df = df.sort(measure_field, descending=True)

    comparisons = []
    for row in sorted_df.iter_rows(named=True):
        comparisons.append({
            "entity": row.get(dimension_field, ""),
            "value": row.get(measure_field, 0),
        })

    return {
        "dimension": dimension_field,
        "measure": measure_field,
        "entities": comparisons,
    }


def _dimension_comparison(
    current_df: pl.DataFrame,
    previous_df: pl.DataFrame,
    measure_field: str,
    dimension_field: str,
) -> list[dict[str, Any]]:
    """Compare dimensions between two periods."""
    try:
        current_grouped = (
            current_df.group_by(dimension_field)
            .agg(pl.col(measure_field).sum())
            .sort(measure_field, descending=True)
        )

        previous_grouped = (
            previous_df.group_by(dimension_field)
            .agg(pl.col(measure_field).sum())
        )

        # Join for comparison
        joined = current_grouped.join(
            previous_grouped,
            on=dimension_field,
            how="left",
            suffix="_prev",
        )

        results = []
        for row in joined.head(10).iter_rows(named=True):
            current_val = row.get(measure_field, 0) or 0
            prev_val = row.get(f"{measure_field}_prev", 0) or 0
            change = current_val - prev_val
            growth = (change / prev_val * 100) if prev_val != 0 else 0

            results.append({
                "dimension_value": row.get(dimension_field, ""),
                "current": current_val,
                "previous": prev_val,
                "change": change,
                "growth_pct": round(growth, 2),
            })

        return results
    except Exception as e:
        logger.warning("Dimension comparison failed", error=str(e))
        return []


def _safe_sum(df: pl.DataFrame, field: str) -> float:
    """Safely sum a column, returning 0.0 if empty or missing."""
    if df.is_empty() or field not in df.columns:
        return 0.0
    try:
        val = df[field].cast(pl.Float64, strict=False).sum()
        return float(val) if val is not None else 0.0
    except Exception:
        return 0.0
