"""
Relationship Registry for the Analytical Agentic AI platform.

Understands SAP entity relationships and provides navigation
path resolution. The planner should never manually join entities —
it should consult this registry.
"""

from __future__ import annotations

from config.logging import get_logger
from metadata.models import RelationshipMetadata

logger = get_logger(__name__)


class RelationshipRegistry:
    """Registry for SAP entity relationships and navigation.

    Provides relationship lookup, path resolution, and parent/child
    traversal. Used by the Query Planner to understand how entities
    connect.
    """

    def __init__(self) -> None:
        self._relationships: list[RelationshipMetadata] = []
        # Index: source_entity → list of relationships
        self._by_source: dict[str, list[RelationshipMetadata]] = {}
        # Index: target_entity → list of relationships
        self._by_target: dict[str, list[RelationshipMetadata]] = {}

    def register(self, relationships: list[RelationshipMetadata]) -> None:
        """Register relationships in the registry.

        Args:
            relationships: List of relationship metadata objects.
        """
        self._relationships.extend(relationships)
        for rel in relationships:
            self._by_source.setdefault(rel.source_entity, []).append(rel)
            self._by_target.setdefault(rel.target_entity, []).append(rel)

        logger.info("Relationships registered", count=len(relationships))

    def clear(self) -> None:
        """Clear all relationships."""
        self._relationships.clear()
        self._by_source.clear()
        self._by_target.clear()

    def get_relationships(
        self, entity_name: str
    ) -> list[RelationshipMetadata]:
        """Get all relationships where entity is the source.

        Args:
            entity_name: Source entity name.

        Returns:
            List of outgoing relationships.
        """
        return self._by_source.get(entity_name, [])

    def get_children(self, entity_name: str) -> list[str]:
        """Get direct child entity names.

        Args:
            entity_name: Parent entity name.

        Returns:
            List of child entity names (1:* relationships).
        """
        return [
            r.target_entity
            for r in self._by_source.get(entity_name, [])
            if r.cardinality == "1:*"
        ]

    def get_parent(self, entity_name: str) -> str | None:
        """Get parent entity name.

        Args:
            entity_name: Child entity name.

        Returns:
            Parent entity name, or None if this is a root entity.
        """
        parents = self._by_target.get(entity_name, [])
        for rel in parents:
            if rel.cardinality == "1:*":
                return rel.source_entity
        return None

    def get_navigation_property(
        self, source_entity: str, target_entity: str
    ) -> str | None:
        """Get the navigation property name between two entities.

        Args:
            source_entity: Source entity name.
            target_entity: Target entity name.

        Returns:
            Navigation property name, or None if no direct relationship.
        """
        for rel in self._by_source.get(source_entity, []):
            if rel.target_entity == target_entity:
                return rel.navigation_property
        return None

    def find_path(
        self, from_entity: str, to_entity: str, max_depth: int = 3
    ) -> list[str] | None:
        """Find a navigation path between two entities.

        Uses BFS to find the shortest path through the relationship graph.

        Args:
            from_entity: Starting entity.
            to_entity: Target entity.
            max_depth: Maximum traversal depth.

        Returns:
            List of navigation property names forming the path,
            or None if no path exists within max_depth.
        """
        if from_entity == to_entity:
            return []

        # BFS
        visited: set[str] = {from_entity}
        queue: list[tuple[str, list[str]]] = [(from_entity, [])]

        while queue:
            current, path = queue.pop(0)

            if len(path) >= max_depth:
                continue

            for rel in self._by_source.get(current, []):
                if rel.target_entity in visited:
                    continue
                new_path = path + [rel.navigation_property]
                if rel.target_entity == to_entity:
                    return new_path
                visited.add(rel.target_entity)
                queue.append((rel.target_entity, new_path))

        return None

    def get_all_relationships(self) -> list[RelationshipMetadata]:
        """Get all registered relationships."""
        return list(self._relationships)
