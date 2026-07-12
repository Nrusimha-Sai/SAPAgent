"""
FastAPI Application — SAP Analytical Agentic AI.

This is the application entry point. It creates the FastAPI app,
registers routes, exception handlers, middleware, and manages the
application lifespan (startup/shutdown).

The FastAPI backend is responsible ONLY for:
- Receiving requests
- Validating input
- Returning responses
- Handling exceptions

It must NOT execute analytics, query SAP, or call the LLM directly.
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agents.orchestrator import AgentOrchestrator
from api.exception_handlers.handlers import register_exception_handlers
from api.routes import analyze, metadata
from config.logging import configure_logging, get_logger
from config.settings import get_settings
from llm.client import LLMClient
from metadata.capability_registry import CapabilityRegistry
from metadata.parser import MetadataParser
from metadata.registry import MetadataRegistry
from metadata.relationship_registry import RelationshipRegistry
from sap.client import SAPClient
from tools.tool_registry import ToolRegistry


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler.

    Startup:
    - Configure logging
    - Load SAP metadata and build registries
    - Initialize SAP client
    - Initialize LLM client
    - Build orchestrator

    Shutdown:
    - Close HTTP connections
    - Cleanup resources
    """
    settings = get_settings()

    # Configure logging
    configure_logging(
        log_level=settings.app.log_level,
        log_format=settings.app.log_format,
    )

    logger = get_logger(__name__)
    logger.info(
        "Starting SAP Analytical AI",
        version=settings.app.version,
        debug=settings.app.debug,
    )

    # ─── Initialize Metadata Registries ────────────────────────────────
    metadata_registry = MetadataRegistry()
    capability_registry = CapabilityRegistry()
    relationship_registry = RelationshipRegistry()
    parser = MetadataParser()

    # Load sample metadata for development
    sample_dir = os.path.join(
        os.path.dirname(__file__), "data", "sample_metadata"
    )
    metadata_configs = [
        ("sales_order_metadata.xml", "sales"),
        ("purchase_order_metadata.xml", "purchase"),
    ]

    for filename, domain in metadata_configs:
        filepath = os.path.join(sample_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                xml_content = f.read()
            entities, relationships = parser.parse(xml_content, domain=domain)
            metadata_registry.register_entities(entities)
            metadata_registry.register_relationships(relationships)
            relationship_registry.register(relationships)
            logger.info(
                "Metadata loaded",
                file=filename,
                domain=domain,
                entities=len(entities),
            )

    # Build capability registry from loaded entities
    capability_registry.build_from_entities(
        metadata_registry.get_all_entities()
    )

    # ─── Initialize SAP Client ─────────────────────────────────────────
    sap_client = SAPClient(settings.sap)
    await sap_client.initialize()

    # ─── Initialize LLM Client ─────────────────────────────────────────
    llm_client = LLMClient(settings.llm)
    llm_client.initialize()

    # ─── Initialize Tool Registry ──────────────────────────────────────
    tool_registry = ToolRegistry(sap_client)

    # ─── Initialize Orchestrator ───────────────────────────────────────
    orchestrator = AgentOrchestrator(
        metadata_registry=metadata_registry,
        capability_registry=capability_registry,
        tool_registry=tool_registry,
        llm_client=llm_client,
    )

    # Store in app state for dependency injection
    app.state.orchestrator = orchestrator
    app.state.metadata_registry = metadata_registry
    app.state.capability_registry = capability_registry
    app.state.sap_client = sap_client
    app.state.llm_client = llm_client

    logger.info(
        "SAP Analytical AI started",
        entities=metadata_registry.entity_count,
        metadata_loaded=metadata_registry.is_loaded,
    )

    yield

    # Shutdown
    logger.info("Shutting down SAP Analytical AI")
    await sap_client.close()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        Configured FastAPI application instance.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app.name,
        version=settings.app.version,
        description=(
            "Enterprise Metadata-Driven Analytical Agentic AI for "
            "SAP S/4HANA OData APIs. Provides deterministic business "
            "analytics through natural language queries."
        ),
        docs_url="/docs" if settings.app.enable_docs else None,
        redoc_url="/redoc" if settings.app.enable_docs else None,
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.app.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register exception handlers
    register_exception_handlers(app)

    # Register routes
    app.include_router(analyze.router, tags=["Analytics"])
    app.include_router(metadata.router)

    @app.get("/health", tags=["System"])
    async def health_check() -> dict[str, str]:
        """Health check endpoint for Render keep-alive."""
        return {"status": "ok"}

    return app


# Application instance
app = create_app()
