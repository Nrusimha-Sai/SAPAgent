"""Root Cause Engine — identifies reasons behind KPI changes algorithmically."""
from __future__ import annotations
from typing import Any
import polars as pl
from config.logging import get_logger
logger = get_logger(__name__)

def analyze_root_cause(current_df: pl.DataFrame, previous_df: pl.DataFrame,
                       measure_field: str, dimension_fields: list[str]) -> dict[str, Any]:
    """Identify primary reasons behind KPI changes by decomposing across dimensions."""
    if current_df.is_empty() or previous_df.is_empty():
        return {"factors": [], "message": "Insufficient data for root cause analysis"}
    current_total = _safe_sum(current_df, measure_field)
    previous_total = _safe_sum(previous_df, measure_field)
    total_change = current_total - previous_total
    factors = []
    for dim in dimension_fields:
        if dim not in current_df.columns or dim not in previous_df.columns:
            continue
        curr = current_df.group_by(dim).agg(pl.col(measure_field).cast(pl.Float64, strict=False).sum())
        prev = previous_df.group_by(dim).agg(pl.col(measure_field).cast(pl.Float64, strict=False).sum())
        joined = curr.join(prev, on=dim, how="outer", suffix="_prev")
        for row in joined.iter_rows(named=True):
            c = row.get(measure_field, 0) or 0
            p = row.get(f"{measure_field}_prev", 0) or 0
            change = c - p
            if abs(change) > 0:
                contribution = (change / total_change * 100) if total_change != 0 else 0
                factors.append({"dimension": dim, "value": row.get(dim, ""), "current": c, "previous": p,
                               "change": change, "contribution_pct": round(contribution, 2)})
    factors.sort(key=lambda f: abs(f["change"]), reverse=True)
    return {"total_change": total_change, "current_total": current_total, "previous_total": previous_total,
            "factors": factors[:10], "direction": "decrease" if total_change < 0 else "increase"}

def _safe_sum(df: pl.DataFrame, field: str) -> float:
    if df.is_empty() or field not in df.columns:
        return 0.0
    try:
        return float(df[field].cast(pl.Float64, strict=False).sum())
    except Exception:
        return 0.0
