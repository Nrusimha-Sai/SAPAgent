"""Grouping Engine — group by any dimension with time-based grouping."""
from __future__ import annotations
import polars as pl
from config.logging import get_logger
logger = get_logger(__name__)

def group_and_aggregate(
    df: pl.DataFrame, group_by: list[str], measure_field: str, agg: str = "sum"
) -> pl.DataFrame:
    """Group by dimensions and aggregate a measure."""
    if df.is_empty():
        return df
    valid = [g for g in group_by if g in df.columns]
    if not valid:
        return df
    df = df.with_columns(pl.col(measure_field).cast(pl.Float64, strict=False))
    agg_map = {"sum": pl.col(measure_field).sum(), "count": pl.col(measure_field).count(),
               "avg": pl.col(measure_field).mean(), "min": pl.col(measure_field).min(),
               "max": pl.col(measure_field).max()}
    expr = agg_map.get(agg, pl.col(measure_field).sum())
    return df.group_by(valid).agg(expr).sort(measure_field, descending=True)

def add_time_grouping(df: pl.DataFrame, date_field: str, granularity: str) -> pl.DataFrame:
    """Add time grouping column (month, quarter, year)."""
    if date_field not in df.columns:
        return df
    col = pl.col(date_field)
    try:
        df = df.with_columns(col.cast(pl.Date, strict=False).alias(date_field))
    except Exception:
        pass
    match granularity:
        case "daily":
            df = df.with_columns(col.alias("period"))
        case "weekly":
            df = df.with_columns(col.dt.truncate("1w").alias("period"))
        case "monthly":
            df = df.with_columns(col.dt.truncate("1mo").alias("period"))
        case "quarterly":
            df = df.with_columns(col.dt.truncate("1q").alias("period"))
        case "yearly":
            df = df.with_columns(col.dt.year().cast(pl.Utf8).alias("period"))
        case _:
            df = df.with_columns(col.dt.truncate("1mo").alias("period"))
    return df
