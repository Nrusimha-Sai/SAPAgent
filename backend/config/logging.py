"""
Structured logging configuration using structlog and loguru.

Every request gets a correlation ID. Logs are structured JSON in
production, human-readable in development. Sensitive data (SAP
credentials, business data) is never logged.
"""

import sys
import uuid
from contextvars import ContextVar

import structlog
from loguru import logger as loguru_logger

# Context variable for correlation IDs — set per-request in middleware
correlation_id_var: ContextVar[str] = ContextVar(
    "correlation_id", default=""
)


def add_correlation_id(
    logger: structlog.types.WrappedLogger,
    method_name: str,
    event_dict: structlog.types.EventDict,
) -> structlog.types.EventDict:
    """Structlog processor that injects the correlation ID into every log entry."""
    cid = correlation_id_var.get("")
    if cid:
        event_dict["correlation_id"] = cid
    return event_dict


def generate_correlation_id() -> str:
    """Generate a new unique correlation ID for a request."""
    return str(uuid.uuid4())


def configure_logging(log_level: str = "INFO", log_format: str = "json") -> None:
    """Configure structlog and loguru for the application.

    Args:
        log_level: Minimum log level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        log_format: Output format — 'json' for production, 'console' for development.
    """
    # Remove default loguru handler
    loguru_logger.remove()

    # Add loguru handler with appropriate format
    if log_format == "console":
        loguru_logger.add(
            sys.stderr,
            level=log_level,
            format=(
                "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                "{message}"
            ),
            colorize=True,
        )
    else:
        loguru_logger.add(
            sys.stderr,
            level=log_level,
            serialize=True,  # JSON output
        )

    # Configure structlog
    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        add_correlation_id,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]

    if log_format == "console":
        shared_processors.append(structlog.dev.ConsoleRenderer())
    else:
        shared_processors.append(structlog.processors.JSONRenderer())

    structlog.configure(
        processors=shared_processors,
        wrapper_class=structlog.make_filtering_bound_logger(
            structlog.stdlib.NAME_TO_LEVEL.get(log_level.lower(), 20)
        ),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Get a structured logger instance.

    Args:
        name: Optional logger name (typically __name__).

    Returns:
        A configured structlog BoundLogger.
    """
    return structlog.get_logger(name or "sap_agent")
