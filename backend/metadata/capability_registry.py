"""
Capability Registry for the Analytical Agentic AI platform.

Every field is classified according to analytical capabilities.
The planner consults this registry to determine which operations
are valid for a given field. This is the core intelligence that
enables dynamic analytical planning.
"""

from __future__ import annotations

from config.constants import (
    CATEGORY_CAPABILITIES,
    AnalyticalOperation,
    FieldCategory,
)
from config.logging import get_logger
from metadata.models import EntityMetadata, FieldCapability, FieldMetadata

logger = get_logger(__name__)


class CapabilityRegistry:
    """Registry of analytical capabilities for every classified field.

    Provides capability lookup, measure/dimension resolution, and
    operation validation. Built automatically from the Metadata Registry.
    """

    def __init__(self) -> None:
        # Key: (entity_name, field_name) → FieldCapability
        self._capabilities: dict[tuple[str, str], FieldCapability] = {}

    def build_from_entities(self, entities: list[EntityMetadata]) -> None:
        """Build capability registry from parsed entity metadata.

        Automatically assigns capabilities based on each field's
        category using the CATEGORY_CAPABILITIES mapping.

        Args:
            entities: List of entity metadata with classified fields.
        """
        self._capabilities.clear()

        for entity in entities:
            for field in entity.fields.values():
                capabilities = CATEGORY_CAPABILITIES.get(
                    field.category, []
                )

                cap = FieldCapability(
                    field_name=field.name,
                    entity=entity.name,
                    category=field.category,
                    supported_operations=list(capabilities),
                )

                self._capabilities[(entity.name, field.name)] = cap

        logger.info(
            "Capability registry built",
            total_capabilities=len(self._capabilities),
        )

    def clear(self) -> None:
        """Clear all capabilities."""
        self._capabilities.clear()

    # ─── Capability Lookups ────────────────────────────────────────────────

    def get_capabilities(
        self, entity_name: str, field_name: str
    ) -> FieldCapability | None:
        """Get capabilities for a specific field.

        Args:
            entity_name: Entity name.
            field_name: Field name.

        Returns:
            FieldCapability or None if not found.
        """
        return self._capabilities.get((entity_name, field_name))

    def supports_operation(
        self,
        entity_name: str,
        field_name: str,
        operation: AnalyticalOperation,
    ) -> bool:
        """Check if a field supports a specific analytical operation.

        Args:
            entity_name: Entity name.
            field_name: Field name.
            operation: The operation to check.

        Returns:
            True if the operation is supported.
        """
        cap = self.get_capabilities(entity_name, field_name)
        if cap is None:
            return False
        return operation in cap.supported_operations

    # ─── Field Discovery ───────────────────────────────────────────────────

    def get_measures(self, entity_name: str) -> list[FieldCapability]:
        """Get all measure fields for an entity.

        Args:
            entity_name: Entity name.

        Returns:
            List of measure field capabilities.
        """
        return [
            cap
            for (ent, _), cap in self._capabilities.items()
            if ent == entity_name and cap.category == FieldCategory.MEASURE
        ]

    def get_dimensions(self, entity_name: str) -> list[FieldCapability]:
        """Get all dimension fields for an entity.

        Args:
            entity_name: Entity name.

        Returns:
            List of dimension field capabilities.
        """
        return [
            cap
            for (ent, _), cap in self._capabilities.items()
            if ent == entity_name and cap.category == FieldCategory.DIMENSION
        ]

    def get_time_dimensions(self, entity_name: str) -> list[FieldCapability]:
        """Get all time dimension fields for an entity.

        Args:
            entity_name: Entity name.

        Returns:
            List of time dimension field capabilities.
        """
        return [
            cap
            for (ent, _), cap in self._capabilities.items()
            if ent == entity_name
            and cap.category == FieldCategory.TIME_DIMENSION
        ]

    def get_status_fields(self, entity_name: str) -> list[FieldCapability]:
        """Get all status fields for an entity.

        Args:
            entity_name: Entity name.

        Returns:
            List of status field capabilities.
        """
        return [
            cap
            for (ent, _), cap in self._capabilities.items()
            if ent == entity_name and cap.category == FieldCategory.STATUS
        ]

    def get_fields_supporting(
        self, entity_name: str, operation: AnalyticalOperation
    ) -> list[FieldCapability]:
        """Get all fields that support a specific operation.

        Args:
            entity_name: Entity name.
            operation: The analytical operation.

        Returns:
            List of field capabilities supporting the operation.
        """
        return [
            cap
            for (ent, _), cap in self._capabilities.items()
            if ent == entity_name and operation in cap.supported_operations
        ]

    def get_all_capabilities(self) -> list[FieldCapability]:
        """Get all registered capabilities."""
        return list(self._capabilities.values())

    def get_capabilities_for_entity(
        self, entity_name: str
    ) -> list[FieldCapability]:
        """Get all capabilities for an entity.

        Args:
            entity_name: Entity name.

        Returns:
            List of all field capabilities for the entity.
        """
        return [
            cap
            for (ent, _), cap in self._capabilities.items()
            if ent == entity_name
        ]
