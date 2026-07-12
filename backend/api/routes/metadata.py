"""
Metadata routes — expose metadata registry information.

GET /metadata/entities — list registered SAP entities.
GET /metadata/capabilities — list field analytical capabilities.
POST /metadata/reload — reload metadata from SAP without restart.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from api.dependencies.deps import get_capability_registry, get_metadata_registry
from api.models.requests import MetadataReloadRequest
from api.models.responses import (
    CapabilitySummary,
    EntitySummary,
    MetadataCapabilitiesResponse,
    MetadataEntitiesResponse,
    MetadataReloadResponse,
)
from config.logging import get_logger
from metadata.capability_registry import CapabilityRegistry
from metadata.registry import MetadataRegistry

logger = get_logger(__name__)

router = APIRouter(prefix="/metadata", tags=["Metadata"])


@router.get(
    "/entities",
    response_model=MetadataEntitiesResponse,
    summary="List registered entities",
    description="Returns all SAP entities currently loaded in the metadata registry.",
)
async def list_entities(
    registry: MetadataRegistry = Depends(get_metadata_registry),
) -> MetadataEntitiesResponse:
    """List all registered SAP entities."""
    entities = registry.get_all_entities()
    
    summaries = [
        EntitySummary(
            name=e.name,
            entity_set=e.entity_set,
            domain=e.domain,
            field_count=len(e.fields),
            primary_keys=e.primary_keys,
        )
        for e in entities
    ]

    return MetadataEntitiesResponse(
        success=True,
        entities=summaries,
        total=len(summaries),
    )


@router.get(
    "/capabilities",
    response_model=MetadataCapabilitiesResponse,
    summary="List field capabilities",
    description="Returns analytical capabilities for all registered fields.",
)
async def list_capabilities(
    registry: CapabilityRegistry = Depends(get_capability_registry),
) -> MetadataCapabilitiesResponse:
    """List all field capabilities."""
    capabilities = registry.get_all_capabilities()
    
    summaries = [
        CapabilitySummary(
            entity=c.entity,
            field_name=c.field_name,
            category=c.category.value,
            supported_operations=[op.value for op in c.supported_operations],
        )
        for c in capabilities
    ]

    return MetadataCapabilitiesResponse(
        success=True,
        capabilities=summaries,
        total=len(summaries),
    )


@router.post(
    "/reload",
    response_model=MetadataReloadResponse,
    summary="Reload metadata",
    description="Reload SAP metadata without restarting the application.",
)
async def reload_metadata(
    request: MetadataReloadRequest,
    registry: MetadataRegistry = Depends(get_metadata_registry),
) -> MetadataReloadResponse:
    """Reload metadata from SAP."""
    logger.info("Metadata reload requested", services=request.services)

    # In a full implementation, this would trigger the MetadataParser to fetch
    # fresh XML from SAP via SAPClient and rebuild the registries.
    
    return MetadataReloadResponse(
        success=True,
        entities_loaded=registry.entity_count,
        message="Metadata reload simulated. In a live environment, this would fetch from SAP.",
    )
