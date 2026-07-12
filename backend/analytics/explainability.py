"""Explainability Engine — structured explanations for analytical results."""
from __future__ import annotations
from typing import Any

def build_explanation(results: dict[str, Any], operation: str, metric: str | None = None, period: str | None = None) -> dict[str, Any]:
    """Build a structured explanation from analytical results."""
    explanation: dict[str, Any] = {"operation": operation, "metric": metric, "period": period, "summary": {}, "details": {}}
    if "value" in results:
        explanation["summary"]["value"] = results["value"]
    if "growth_percentage" in results:
        explanation["summary"]["change"] = f"{results['growth_percentage']}%"
        explanation["summary"]["direction"] = results.get("direction", "")
    if "factors" in results:
        explanation["details"]["primary_factors"] = [
            {"dimension": f.get("value", ""), "impact": f.get("change", 0), "contribution": f.get("contribution_pct", 0)}
            for f in results["factors"][:5]]
    if "contributors" in results:
        explanation["details"]["top_contributors"] = results["contributors"][:5]
    if "top_items" in results:
        explanation["details"]["top_items"] = results["top_items"][:5]
    if "periods" in results:
        explanation["details"]["trend"] = results["periods"][-6:]
    return explanation
