"""
Analyze route — the primary analytical endpoint.

POST /analyze receives a natural language question and returns
a professional business insight. This is the main entry point
for all analytical requests.

GET /health provides service health status.
"""

from __future__ import annotations

import time

from fastapi import APIRouter, Depends, Request

from agents.orchestrator import AgentOrchestrator
from api.dependencies.deps import get_app_settings, get_orchestrator
from api.models.requests import AnalyzeRequest
from api.models.responses import (
    AnalyzeResponse,
    HealthResponse,
)
from config.logging import get_logger
from config.settings import Settings

logger = get_logger(__name__)

router = APIRouter()


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    summary="Analyze business data",
    description=(
        "Accepts a natural language analytical question and returns "
        "a professional business insight based on live SAP data."
    ),
)
async def analyze(
    request: AnalyzeRequest,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> AnalyzeResponse:
    """Process an analytical request using the Agent Orchestrator."""
    logger.info(
        "Analytical request received",
        query=request.query,
        session_id=request.session_id,
    )

    # The orchestrator handles the entire pipeline and returns AnalyzeResponse
    return await orchestrator.process(
        query=request.query,
        session_id=request.session_id,
    )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns the service health status and metadata loading state.",
)
async def health(
    request: Request,
    settings: Settings = Depends(get_app_settings),
) -> HealthResponse:
    """Service health check endpoint."""
    registry = getattr(request.app.state, "metadata_registry", None)
    
    metadata_loaded = registry.is_loaded if registry else False
    entities_count = registry.entity_count if registry else 0

    llm_client = getattr(request.app.state, "llm_client", None)
    llm_status = "unknown"
    if llm_client:
        llm_status = await llm_client.check_health()

    return HealthResponse(
        status="healthy",
        version=settings.app.version,
        metadata_loaded=metadata_loaded,
        entities_count=entities_count,
        llm_status=llm_status,
    )
