"""
Ranking Engine — Top N, Bottom N, Rank, Dense Rank, Percentile.
"""

from __future__ import annotations

import polars as pl
from config.constants import SortDirection
from config.logging import get_logger

logger = get_logger(__name__)


def top_n(
    df: pl.DataFrame,
    measure_field: str,
    n: int = 10,
    group_field: str | None = None,
) -> pl.DataFrame:
    """Get top N records by a measure field.

    Args:
        df: Input DataFrame (should be pre-aggregated if needed).
        measure_field: Field to rank by.
        n: Number of top records.
        group_field: Optional label field to include.

    Returns:
        Top N DataFrame sorted descending.
    """
    if df.is_empty():
        return df
    return df.sort(measure_field, descending=True).head(n)


def bottom_n(
    df: pl.DataFrame,
    measure_field: str,
    n: int = 10,
) -> pl.DataFrame:
    """Get bottom N records by a measure field."""
    if df.is_empty():
        return df
    return df.sort(measure_field, descending=False).head(n)


def add_rank(
    df: pl.DataFrame,
    measure_field: str,
    descending: bool = True,
    method: str = "dense",
) -> pl.DataFrame:
    """Add a rank column to the DataFrame.

    Args:
        df: Input DataFrame.
        measure_field: Field to rank by.
        descending: If True, highest value = rank 1.
        method: Ranking method ('dense', 'ordinal', 'min', 'max').

    Returns:
        DataFrame with rank column added.
    """
    if df.is_empty():
        return df

    sorted_df = df.sort(measure_field, descending=descending)
    return sorted_df.with_columns(
        pl.col(measure_field)
        .rank(method=method, descending=descending)
        .cast(pl.Int32)
        .alias("rank")
    )


def add_percentile(
    df: pl.DataFrame,
    measure_field: str,
) -> pl.DataFrame:
    """Add percentile column to DataFrame."""
    if df.is_empty():
        return df
    total = df[measure_field].sum()
    if total == 0:
        return df.with_columns(pl.lit(0.0).alias("percentile"))
    return df.with_columns(
        (pl.col(measure_field) / total * 100).alias("percentile")
    )
