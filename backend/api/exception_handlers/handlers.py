"""
Global exception handlers for the FastAPI application.

Maps domain-specific exceptions to appropriate HTTP status codes
and structured error responses. Raw exceptions are never returned
to the user.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from utils.exceptions import (
    AnalyticsError,
    CapabilityNotSupportedError,
    DataValidationError,
    EntityNotFoundError,
    FieldNotFoundError,
    IntentParseError,
    LLMError,
    LLMRateLimitError,
    MetadataError,
    NormalizationError,
    PlanningError,
    SAPAgentError,
    SAPAuthenticationError,
    SAPConnectionError,
    SAPTimeoutError,
)
from config.logging import get_logger

logger = get_logger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI application.

    Args:
        app: The FastAPI application instance.
    """

    @app.exception_handler(SAPAuthenticationError)
    async def sap_auth_error_handler(
        request: Request, exc: SAPAuthenticationError
    ) -> JSONResponse:
        logger.error("SAP authentication failed", error=str(exc))
        return _error_response(401, exc)

    @app.exception_handler(EntityNotFoundError)
    async def entity_not_found_handler(
        request: Request, exc: EntityNotFoundError
    ) -> JSONResponse:
        logger.warning("Entity not found", error=str(exc), context=exc.context)
        return _error_response(404, exc)

    @app.exception_handler(FieldNotFoundError)
    async def field_not_found_handler(
        request: Request, exc: FieldNotFoundError
    ) -> JSONResponse:
        logger.warning("Field not found", error=str(exc), context=exc.context)
        return _error_response(404, exc)

    @app.exception_handler(CapabilityNotSupportedError)
    async def capability_not_supported_handler(
        request: Request, exc: CapabilityNotSupportedError
    ) -> JSONResponse:
        logger.warning(
            "Capability not supported", error=str(exc), context=exc.context
        )
        return _error_response(422, exc)

    @app.exception_handler(IntentParseError)
    async def intent_parse_error_handler(
        request: Request, exc: IntentParseError
    ) -> JSONResponse:
        logger.warning("Intent parsing failed", error=str(exc))
        return _error_response(422, exc)

    @app.exception_handler(DataValidationError)
    async def data_validation_handler(
        request: Request, exc: DataValidationError
    ) -> JSONResponse:
        logger.warning(
            "Data validation failed", error=str(exc), context=exc.context
        )
        return _error_response(422, exc)

    @app.exception_handler(PlanningError)
    async def planning_error_handler(
        request: Request, exc: PlanningError
    ) -> JSONResponse:
        logger.error("Planning failed", error=str(exc), context=exc.context)
        return _error_response(422, exc)

    @app.exception_handler(SAPConnectionError)
    async def sap_connection_handler(
        request: Request, exc: SAPConnectionError
    ) -> JSONResponse:
        logger.error("SAP connection failed", error=str(exc))
        return _error_response(502, exc)

    @app.exception_handler(SAPTimeoutError)
    async def sap_timeout_handler(
        request: Request, exc: SAPTimeoutError
    ) -> JSONResponse:
        logger.error("SAP request timed out", error=str(exc))
        return _error_response(504, exc)

    @app.exception_handler(MetadataError)
    async def metadata_error_handler(
        request: Request, exc: MetadataError
    ) -> JSONResponse:
        logger.error("Metadata error", error=str(exc), context=exc.context)
        return _error_response(500, exc)

    @app.exception_handler(NormalizationError)
    async def normalization_error_handler(
        request: Request, exc: NormalizationError
    ) -> JSONResponse:
        logger.error(
            "Normalization error", error=str(exc), context=exc.context
        )
        return _error_response(500, exc)

    @app.exception_handler(AnalyticsError)
    async def analytics_error_handler(
        request: Request, exc: AnalyticsError
    ) -> JSONResponse:
        logger.error("Analytics error", error=str(exc), context=exc.context)
        return _error_response(500, exc)

    @app.exception_handler(LLMRateLimitError)
    async def llm_rate_limit_handler(
        request: Request, exc: LLMRateLimitError
    ) -> JSONResponse:
        logger.warning("LLM rate limit exceeded", error=str(exc))
        return _error_response(429, exc)

    @app.exception_handler(LLMError)
    async def llm_error_handler(
        request: Request, exc: LLMError
    ) -> JSONResponse:
        logger.error("LLM error", error=str(exc))
        return _error_response(502, exc)

    @app.exception_handler(SAPAgentError)
    async def generic_agent_error_handler(
        request: Request, exc: SAPAgentError
    ) -> JSONResponse:
        logger.error("Unhandled agent error", error=str(exc), context=exc.context)
        return _error_response(500, exc)

    @app.exception_handler(Exception)
    async def unhandled_error_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.error("Unhandled exception", error=str(exc), exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "data": None,
                "errors": [
                    {
                        "error_code": "INTERNAL_ERROR",
                        "message": "An unexpected error occurred. Please try again.",
                        "context": {},
                    }
                ],
                "execution_time": 0.0,
            },
        )


def _error_response(status_code: int, exc: SAPAgentError) -> JSONResponse:
    """Create a standardized JSON error response.

    Args:
        status_code: HTTP status code.
        exc: The domain exception.

    Returns:
        A JSONResponse with the standardized error envelope.
    """
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "data": None,
            "errors": [exc.to_dict()],
            "execution_time": 0.0,
        },
    )
