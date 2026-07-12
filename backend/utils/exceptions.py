"""
Domain-specific exceptions for the Analytical Agentic AI platform.

Every architectural layer defines its own exception types. Exceptions
propagate upward with context. The orchestrator decides how to present
errors to the user. Raw exceptions are never returned to the user.
"""

from __future__ import annotations


class SAPAgentError(Exception):
    """Base exception for all platform errors.

    All domain-specific exceptions inherit from this class.
    Each carries an error_code and optional context dict for
    structured error reporting.
    """

    error_code: str = "AGENT_ERROR"

    def __init__(
        self,
        message: str,
        *,
        error_code: str | None = None,
        context: dict | None = None,
    ) -> None:
        super().__init__(message)
        if error_code:
            self.error_code = error_code
        self.context = context or {}

    def to_dict(self) -> dict:
        """Serialize the exception for structured error responses."""
        return {
            "error_code": self.error_code,
            "message": str(self),
            "context": self.context,
        }


# ─── Metadata Layer ───────────────────────────────────────────────────────────


class MetadataError(SAPAgentError):
    """Errors during metadata parsing or registry operations."""

    error_code = "METADATA_ERROR"


class MetadataParseError(MetadataError):
    """Failed to parse SAP $metadata XML."""

    error_code = "METADATA_PARSE_ERROR"


class EntityNotFoundError(MetadataError):
    """Requested entity does not exist in the registry."""

    error_code = "ENTITY_NOT_FOUND"


class FieldNotFoundError(MetadataError):
    """Requested field does not exist for the given entity."""

    error_code = "FIELD_NOT_FOUND"


class CapabilityNotSupportedError(MetadataError):
    """Requested analytical operation is not supported for the given field."""

    error_code = "CAPABILITY_NOT_SUPPORTED"


# ─── Planning Layer ───────────────────────────────────────────────────────────


class PlanningError(SAPAgentError):
    """Errors during intent parsing, query planning, or execution planning."""

    error_code = "PLANNING_ERROR"


class IntentParseError(PlanningError):
    """Failed to extract structured intent from natural language."""

    error_code = "INTENT_PARSE_ERROR"


class QueryPlanError(PlanningError):
    """Failed to generate a valid query plan from structured intent."""

    error_code = "QUERY_PLAN_ERROR"


class ExecutionPlanError(PlanningError):
    """Failed to generate a valid execution plan."""

    error_code = "EXECUTION_PLAN_ERROR"


# ─── SAP Integration Layer ────────────────────────────────────────────────────


class SAPError(SAPAgentError):
    """Base error for SAP communication failures."""

    error_code = "SAP_ERROR"


class SAPConnectionError(SAPError):
    """Failed to connect to SAP S/4HANA."""

    error_code = "SAP_CONNECTION_ERROR"


class SAPAuthenticationError(SAPError):
    """SAP authentication failed (invalid credentials)."""

    error_code = "SAP_AUTH_ERROR"


class SAPQueryError(SAPError):
    """SAP rejected the OData query."""

    error_code = "SAP_QUERY_ERROR"


class SAPTimeoutError(SAPError):
    """SAP request timed out."""

    error_code = "SAP_TIMEOUT_ERROR"


# ─── Normalization Layer ──────────────────────────────────────────────────────


class NormalizationError(SAPAgentError):
    """Errors during SAP response normalization."""

    error_code = "NORMALIZATION_ERROR"


class DataValidationError(NormalizationError):
    """Data validation failed (missing fields, wrong types, empty data)."""

    error_code = "DATA_VALIDATION_ERROR"


# ─── Analytics Layer ──────────────────────────────────────────────────────────


class AnalyticsError(SAPAgentError):
    """Errors during analytical computation."""

    error_code = "ANALYTICS_ERROR"


class InsufficientDataError(AnalyticsError):
    """Not enough data to perform the requested analysis."""

    error_code = "INSUFFICIENT_DATA"


class UnsupportedOperationError(AnalyticsError):
    """Requested analytical operation is not implemented."""

    error_code = "UNSUPPORTED_OPERATION"


# ─── LLM Layer ────────────────────────────────────────────────────────────────


class LLMError(SAPAgentError):
    """Errors during LLM communication."""

    error_code = "LLM_ERROR"


class LLMConnectionError(LLMError):
    """Failed to connect to the LLM API."""

    error_code = "LLM_CONNECTION_ERROR"


class LLMResponseError(LLMError):
    """LLM returned an unexpected or unparseable response."""

    error_code = "LLM_RESPONSE_ERROR"


class LLMRateLimitError(LLMError):
    """LLM API rate limit exceeded."""

    error_code = "LLM_RATE_LIMIT"


# ─── Orchestration Layer ──────────────────────────────────────────────────────


class OrchestrationError(SAPAgentError):
    """Errors during request orchestration."""

    error_code = "ORCHESTRATION_ERROR"
