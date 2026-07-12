"""Trend Engine — time-series analysis with growth and moving averages."""
from __future__ import annotations
from typing import Any
import polars as pl
from analytics.grouping import add_time_grouping
from config.logging import get_logger
logger = get_logger(__name__)

def calculate_trend(
    df: pl.DataFrame, measure_field: str, time_field: str, granularity: str = "monthly"
) -> pl.DataFrame:
    """Calculate a time-series trend."""
    if df.is_empty():
        return df
    df = add_time_grouping(df, time_field, granularity)
    df = df.with_columns(pl.col(measure_field).cast(pl.Float64, strict=False))
    trend = df.group_by("period").agg(pl.col(measure_field).sum()).sort("period")
    # Add growth %
    trend = trend.with_columns(
        ((pl.col(measure_field) - pl.col(measure_field).shift(1)) / pl.col(measure_field).shift(1) * 100)
        .round(2).alias("growth_pct")
    )
    return trend

def calculate_moving_average(df: pl.DataFrame, measure_field: str, window: int = 3) -> pl.DataFrame:
    """Add moving average column."""
    if df.is_empty():
        return df
    return df.with_columns(
        pl.col(measure_field).rolling_mean(window_size=window).round(2).alias(f"{measure_field}_ma{window}")
    )

def summarize_trend(trend_df: pl.DataFrame, measure_field: str) -> dict[str, Any]:
    """Summarize a trend into structured insights."""
    if trend_df.is_empty():
        return {"periods": [], "overall_growth": 0}
    periods = []
    for row in trend_df.iter_rows(named=True):
        periods.append({"period": str(row.get("period", "")), "value": row.get(measure_field, 0),
                        "growth_pct": row.get("growth_pct")})
    first_val = trend_df[measure_field][0] if trend_df.height > 0 else 0
    last_val = trend_df[measure_field][-1] if trend_df.height > 0 else 0
    overall = ((last_val - first_val) / first_val * 100) if first_val else 0
    return {"periods": periods, "overall_growth": round(float(overall), 2),
            "first_value": float(first_val), "last_value": float(last_val), "period_count": trend_df.height}
