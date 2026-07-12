"""
API request models for the Analytical Agentic AI platform.

These Pydantic models define the contract between the HTTP API and
the application. The FastAPI backend validates all incoming requests
against these models before passing to the orchestrator.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    """Request model for the POST /analyze endpoint.

    Accepts a natural language analytical question and an optional
    session ID for multi-turn context.
    """

    query: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Natural language analytical question.",
        examples=[
            "Show total revenue this month",
            "Top 10 customers by revenue",
            "Compare this month's revenue with last month",
            "Which vendors have the highest purchase spend?",
        ],
    )
    session_id: str | None = Field(
        default=None,
        description=(
            "Optional session ID for multi-turn context. "
            "If provided, the context manager will use previous "
            "filters, metrics, and dimensions from this session."
        ),
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "query": "Show total revenue this month",
                    "session_id": None,
                },
                {
                    "query": "Compare with last month",
                    "session_id": "session-abc-123",
                },
            ]
        }
    }


class MetadataReloadRequest(BaseModel):
    """Request model for POST /metadata/reload.

    Triggers a full metadata refresh from SAP without restarting
    the application.
    """

    services: list[str] | None = Field(
        default=None,
        description=(
            "Optional list of SAP service names to reload. "
            "If None, all registered services are reloaded."
        ),
    )
