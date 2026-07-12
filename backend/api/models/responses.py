"""
API response models for the Analytical Agentic AI platform.

Every API response follows a standardized envelope pattern with
success status, data, errors, and execution time. This enables
consistent error handling across all consumers.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Structured error detail within a response."""

    error_code: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable error message")
    context: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional error context",
    )


class AnalyticalResult(BaseModel):
    """Structured analytical result data."""

    summary: str = Field(
        ..., description="Professional natural language summary"
    )
    data: dict[str, Any] | list[dict[str, Any]] | None = Field(
        default=None,
        description="Structured analytical data (KPIs, tables, trends)",
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Result metadata: domain, operation, period, "
            "entity, dimensions, measures"
        ),
    )


class AnalyzeResponse(BaseModel):
    """Response model for POST /analyze.

    Follows the standardized response envelope pattern from the SRS:
    success, data, errors, execution_time.
    """

    success: bool = Field(..., description="Whether the request succeeded")
    data: AnalyticalResult | None = Field(
        default=None,
        description="Analytical result (only present on success)",
    )
    errors: list[ErrorDetail] = Field(
        default_factory=list,
        description="List of errors (empty on success)",
    )
    execution_time: float = Field(
        ...,
        description="Total execution time in seconds",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "data": {
                        "summary": (
                            "Total revenue this month is $1,245,000. "
                            "This represents a 12.4% growth compared to "
                            "last month. The top customer is ABC Ltd "
                            "contributing 18% of total revenue."
                        ),
                        "data": {
                            "metric": "Revenue",
                            "value": 1245000,
                            "growth": 12.4,
                            "top_customer": "ABC Ltd",
                            "period": "This Month",
                        },
                        "metadata": {
                            "domain": "sales",
                            "operation": "kpi",
                            "entity": "SalesOrder",
                            "period": "this_month",
                        },
                    },
                    "errors": [],
                    "execution_time": 1.42,
                }
            ]
        }
    }


class HealthResponse(BaseModel):
    """Response model for GET /health."""

    status: str = Field(default="healthy", description="Service status")
    version: str = Field(..., description="Application version")
    metadata_loaded: bool = Field(
        ..., description="Whether metadata registries are loaded"
    )
    entities_count: int = Field(
        default=0, description="Number of registered entities"
    )
    llm_status: str = Field(
        default="unknown", description="Status of the LLM API connection"
    )


class EntitySummary(BaseModel):
    """Summary of a registered SAP entity."""

    name: str
    entity_set: str
    domain: str
    field_count: int
    primary_keys: list[str]


class MetadataEntitiesResponse(BaseModel):
    """Response model for GET /metadata/entities."""

    success: bool = True
    entities: list[EntitySummary] = Field(default_factory=list)
    total: int = 0


class CapabilitySummary(BaseModel):
    """Summary of capabilities for a field."""

    entity: str
    field_name: str
    category: str
    supported_operations: list[str]


class MetadataCapabilitiesResponse(BaseModel):
    """Response model for GET /metadata/capabilities."""

    success: bool = True
    capabilities: list[CapabilitySummary] = Field(default_factory=list)
    total: int = 0


class MetadataReloadResponse(BaseModel):
    """Response model for POST /metadata/reload."""

    success: bool
    entities_loaded: int = 0
    message: str = ""
    errors: list[ErrorDetail] = Field(default_factory=list)
