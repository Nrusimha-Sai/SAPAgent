"""Forecasting Engine — extension point for Version 1. Simple trend projection."""
from __future__ import annotations
from typing import Any
import polars as pl
from config.logging import get_logger
logger = get_logger(__name__)

def simple_forecast(trend_df: pl.DataFrame, measure_field: str, periods_ahead: int = 3) -> dict[str, Any]:
    """Simple linear trend projection (placeholder for V1)."""
    if trend_df.is_empty() or trend_df.height < 2:
        return {"forecast": [], "message": "Insufficient data for forecasting"}
    values = trend_df[measure_field].to_list()
    avg_change = sum(values[i] - values[i-1] for i in range(1, len(values))) / (len(values) - 1)
    last_value = values[-1]
    forecast = [{"period_ahead": i+1, "projected_value": round(last_value + avg_change * (i+1), 2)} for i in range(periods_ahead)]
    return {"forecast": forecast, "method": "linear_projection", "avg_period_change": round(avg_change, 2)}
