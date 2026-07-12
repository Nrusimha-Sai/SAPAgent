"""Filtering Engine — post-retrieval filters on DataFrames."""
from __future__ import annotations
import polars as pl
from config.logging import get_logger
logger = get_logger(__name__)

def filter_dataframe(df: pl.DataFrame, filters: dict) -> pl.DataFrame:
    """Apply filters to a DataFrame.
    Args:
        df: Input DataFrame.
        filters: Dict of field→value filters.
    Returns:
        Filtered DataFrame.
    """
    for field, value in filters.items():
        if field not in df.columns:
            continue
        if isinstance(value, list):
            df = df.filter(pl.col(field).is_in(value))
        else:
            df = df.filter(pl.col(field) == value)
    return df
