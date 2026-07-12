"""Contribution Engine — Pareto, ABC classification, contribution %."""
from __future__ import annotations
from typing import Any
import polars as pl
from config.logging import get_logger
logger = get_logger(__name__)

def contribution_analysis(df: pl.DataFrame, measure_field: str, dimension_field: str) -> pl.DataFrame:
    """Calculate contribution percentage for each dimension value."""
    if df.is_empty():
        return df
    total = df[measure_field].sum()
    if total == 0:
        return df.with_columns(pl.lit(0.0).alias("contribution_pct"), pl.lit(0.0).alias("cumulative_pct"))
    sorted_df = df.sort(measure_field, descending=True)
    sorted_df = sorted_df.with_columns((pl.col(measure_field) / total * 100).round(2).alias("contribution_pct"))
    sorted_df = sorted_df.with_columns(pl.col("contribution_pct").cum_sum().round(2).alias("cumulative_pct"))
    return sorted_df

def pareto_analysis(df: pl.DataFrame, measure_field: str, dimension_field: str, threshold: float = 80.0) -> dict[str, Any]:
    """Identify items contributing to threshold % (Pareto / 80-20)."""
    contrib_df = contribution_analysis(df, measure_field, dimension_field)
    if contrib_df.is_empty():
        return {"contributors": [], "threshold": threshold, "total_items": 0, "contributing_items": 0}
    within = contrib_df.filter(pl.col("cumulative_pct") <= threshold)
    # Include the boundary item
    if within.height < contrib_df.height:
        within = contrib_df.head(within.height + 1)
    contributors = []
    for row in within.iter_rows(named=True):
        contributors.append({
            "name": row.get(dimension_field, ""), "value": row.get(measure_field, 0),
            "contribution_pct": row.get("contribution_pct", 0), "cumulative_pct": row.get("cumulative_pct", 0)})
    return {"contributors": contributors, "threshold": threshold,
            "total_items": contrib_df.height, "contributing_items": len(contributors)}

def abc_classification(df: pl.DataFrame, measure_field: str, dimension_field: str) -> pl.DataFrame:
    """ABC classification — A: 80%, B: 80-95%, C: 95-100%."""
    contrib_df = contribution_analysis(df, measure_field, dimension_field)
    if contrib_df.is_empty():
        return contrib_df
    return contrib_df.with_columns(
        pl.when(pl.col("cumulative_pct") <= 80).then(pl.lit("A"))
        .when(pl.col("cumulative_pct") <= 95).then(pl.lit("B"))
        .otherwise(pl.lit("C")).alias("abc_class"))
