"""
SAP integration data models.

Request and response models for SAP OData communication.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class SAPRequest(BaseModel):
    """Request specification for an SAP OData query."""

    base_url: str = Field(..., description="Base URL for the SAP OData service")
    entity_set: str = Field(..., description="OData EntitySet name")
    select: list[str] = Field(
        default_factory=list, description="Fields to select ($select)"
    )
    filters: list[str] = Field(
        default_factory=list,
        description="OData filter expressions ($filter)",
    )
    order_by: list[str] = Field(
        default_factory=list, description="Order by clauses ($orderby)"
    )
    top: int | None = Field(default=None, description="Max records ($top)")
    skip: int | None = Field(default=None, description="Skip records ($skip)")
    expand: list[str] = Field(
        default_factory=list, description="Navigation properties ($expand)"
    )
    count: bool = Field(default=False, description="Include count ($count)")


class SAPResponse(BaseModel):
    """Response from an SAP OData query."""

    success: bool = Field(..., description="Whether the request succeeded")
    data: list[dict[str, Any]] = Field(
        default_factory=list, description="List of entity records"
    )
    count: int | None = Field(
        default=None, description="Total record count (if requested)"
    )
    next_link: str | None = Field(
        default=None, description="Next page URL for pagination"
    )
    execution_time: float = Field(
        default=0.0, description="Request execution time in seconds"
    )
    errors: list[str] = Field(
        default_factory=list, description="Error messages"
    )
