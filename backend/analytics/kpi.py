"""KPI Engine — reusable KPI calculations for Sales and Purchase domains."""
from __future__ import annotations
from typing import Any
import polars as pl
from config.logging import get_logger
logger = get_logger(__name__)

def calculate_kpi(df: pl.DataFrame, kpi_name: str, measure_field: str, dimension_field: str | None = None) -> dict[str, Any]:
    """Calculate a named KPI."""
    if df.is_empty():
        return {"kpi": kpi_name, "value": 0, "details": {}}
    df = df.with_columns(pl.col(measure_field).cast(pl.Float64, strict=False))
    match kpi_name:
        case "revenue" | "spend" | "total":
            return _total_kpi(df, kpi_name, measure_field, dimension_field)
        case "order_count" | "count":
            return _count_kpi(df, kpi_name, measure_field)
        case "average_order_value" | "avg":
            return _avg_kpi(df, kpi_name, measure_field)
        case _:
            return _total_kpi(df, kpi_name, measure_field, dimension_field)

def _total_kpi(df: pl.DataFrame, name: str, measure: str, dimension: str | None) -> dict[str, Any]:
    total = float(df[measure].sum())
    result: dict[str, Any] = {"kpi": name, "value": total, "record_count": df.height}
    if dimension and dimension in df.columns:
        top = df.group_by(dimension).agg(pl.col(measure).sum()).sort(measure, descending=True).head(5)
        result["top_items"] = [{"name": r[dimension], "value": r[measure]} for r in top.iter_rows(named=True)]
    return result

def _count_kpi(df: pl.DataFrame, name: str, measure: str) -> dict[str, Any]:
    return {"kpi": name, "value": df.height, "details": {"total_records": df.height}}

def _avg_kpi(df: pl.DataFrame, name: str, measure: str) -> dict[str, Any]:
    avg = float(df[measure].mean()) if df.height > 0 else 0
    return {"kpi": name, "value": round(avg, 2), "details": {"total": float(df[measure].sum()), "count": df.height}}
