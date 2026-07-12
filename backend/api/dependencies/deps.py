"""
FastAPI dependency providers for the Analytical Agentic AI platform.

Dependency injection is used throughout the application per SRS
requirement (Section 88). Dependencies are injected through constructors
or FastAPI dependency providers — never instantiated directly.
"""

from __future__ import annotations

from fastapi import Request

from agents.orchestrator import AgentOrchestrator
from config.settings import Settings, get_settings
from metadata.capability_registry import CapabilityRegistry
from metadata.registry import MetadataRegistry


async def get_app_settings() -> Settings:
    """Provide the application settings as a FastAPI dependency.

    Returns:
        The singleton Settings instance.
    """
    return get_settings()


async def get_orchestrator(request: Request) -> AgentOrchestrator:
    """Get the Agent Orchestrator instance from app state.

    Returns:
        The AgentOrchestrator instance.
    """
    return request.app.state.orchestrator


async def get_metadata_registry(request: Request) -> MetadataRegistry:
    """Get the Metadata Registry instance from app state.

    Returns:
        The MetadataRegistry instance.
    """
    return request.app.state.metadata_registry


async def get_capability_registry(request: Request) -> CapabilityRegistry:
    """Get the Capability Registry instance from app state.

    Returns:
        The CapabilityRegistry instance.
    """
    return request.app.state.capability_registry
