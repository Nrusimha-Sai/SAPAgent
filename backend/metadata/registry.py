"""
Metadata Registry — the knowledge base of the platform.

Every module obtains SAP metadata through this registry. No module
reads XML directly. The registry provides lookup methods for entities,
fields, keys, navigation, and business name resolution.

This is one of the most important modules in the entire platform.
"""

from __future__ import annotations

from config.constants import Domain, FieldCategory
from config.logging import get_logger
from metadata.models import EntityMetadata, FieldMetadata, RelationshipMetadata
from utils.exceptions import EntityNotFoundError, FieldNotFoundError

logger = get_logger(__name__)


# ─── Business Name Aliases ─────────────────────────────────────────────────────
# Maps natural language business terms to (entity_name_pattern, field_name).
# This is the configurable bridge between NL and SAP fields.
# The registry uses this for resolve_business_name(). Extensible via config.

DEFAULT_BUSINESS_ALIASES: dict[str, list[tuple[str, str]]] = {
    # Revenue / Sales Amount
    "revenue": [("SalesOrder", "TotalNetAmount"), ("SalesOrderItem", "NetAmount")],
    "sales amount": [("SalesOrder", "TotalNetAmount")],
    "sales revenue": [("SalesOrder", "TotalNetAmount")],
    "total revenue": [("SalesOrder", "TotalNetAmount")],
    "net amount": [("SalesOrder", "TotalNetAmount"), ("SalesOrderItem", "NetAmount")],
    "order value": [("SalesOrder", "TotalNetAmount")],
    "sales volume": [("SalesOrder", "TotalNetAmount")],
    "sales order value": [("SalesOrder", "TotalNetAmount")],
    "average order value": [("SalesOrder", "TotalNetAmount")],
    "total amount": [("SalesOrder", "TotalNetAmount"), ("PurchaseOrder", "PurchaseOrderNetAmount")],
    "amount": [("SalesOrder", "TotalNetAmount"), ("PurchaseOrder", "PurchaseOrderNetAmount")],
    # Purchase Spend
    "spend": [("PurchaseOrder", "PurchaseOrderNetAmount")],
    "purchase spend": [("PurchaseOrder", "PurchaseOrderNetAmount")],
    "purchase amount": [("PurchaseOrder", "PurchaseOrderNetAmount")],
    "total spend": [("PurchaseOrder", "PurchaseOrderNetAmount")],
    "purchase volume": [("PurchaseOrder", "PurchaseOrderNetAmount")],
    "purchase order value": [("PurchaseOrder", "PurchaseOrderNetAmount")],
    "purchase order amount": [("PurchaseOrder", "PurchaseOrderNetAmount")],
    # Quantity
    "quantity": [("SalesOrderItem", "RequestedQuantity"), ("PurchaseOrderItem", "OrderQuantity")],
    "order quantity": [("SalesOrderItem", "RequestedQuantity"), ("PurchaseOrderItem", "OrderQuantity")],
    # Customer
    "customer": [("SalesOrder", "SoldToParty")],
    "customers": [("SalesOrder", "SoldToParty")],
    "buyer": [("SalesOrder", "SoldToParty")],
    # Vendor
    "vendor": [("PurchaseOrder", "Supplier")],
    "vendors": [("PurchaseOrder", "Supplier")],
    "supplier": [("PurchaseOrder", "Supplier")],
    "suppliers": [("PurchaseOrder", "Supplier")],
    # Material / Product
    "material": [("SalesOrderItem", "Product"), ("PurchaseOrderItem", "Material")],
    "product": [("SalesOrderItem", "Product"), ("PurchaseOrderItem", "Material")],
    "products": [("SalesOrderItem", "Product"), ("PurchaseOrderItem", "Material")],
    # Organization
    "sales organization": [("SalesOrder", "SalesOrganization")],
    "sales org": [("SalesOrder", "SalesOrganization")],
    "purchase organization": [("PurchaseOrder", "PurchasingOrganization")],
    "purchase org": [("PurchaseOrder", "PurchasingOrganization")],
    "company code": [("SalesOrder", "SalesOrder"), ("PurchaseOrder", "CompanyCode")],
    # Plant
    "plant": [("PurchaseOrderItem", "Plant"), ("SalesOrderItem", "Plant")],
    # Region
    "region": [("SalesOrder", "SalesOrganization"), ("PurchaseOrder", "PurchasingOrganization")],
    # Date
    "order date": [("SalesOrder", "SalesOrderDate"), ("PurchaseOrder", "PurchaseOrderDate")],
    "creation date": [("SalesOrder", "CreationDate"), ("PurchaseOrder", "CreationDate")],
    # Status
    "delivery status": [("SalesOrder", "OverallDeliveryStatus")],
    "billing status": [("SalesOrder", "OverallBillingStatus")],
}

# Maps domain names to entity name patterns
DOMAIN_ENTITY_PATTERNS: dict[str, list[str]] = {
    Domain.SALES: ["SalesOrder", "SalesOrderItem", "SalesOrderPricing"],
    Domain.PURCHASE: [
        "PurchaseOrder", "PurchaseOrderItem",
        "PurchaseOrderScheduleLine", "PurchaseOrderPricing",
    ],
}


class MetadataRegistry:
    """Central metadata registry for the platform.

    Stores all parsed SAP entity metadata and provides lookup methods.
    Every module should obtain metadata from this registry — never
    directly from XML or hardcoded values.
    """

    def __init__(self) -> None:
        self._entities: dict[str, EntityMetadata] = {}
        self._relationships: list[RelationshipMetadata] = []
        self._business_aliases: dict[str, list[tuple[str, str]]] = (
            DEFAULT_BUSINESS_ALIASES.copy()
        )
        self._loaded: bool = False

    @property
    def is_loaded(self) -> bool:
        """Whether metadata has been loaded."""
        return self._loaded

    @property
    def entity_count(self) -> int:
        """Number of registered entities."""
        return len(self._entities)

    # ─── Registration ──────────────────────────────────────────────────────

    def register_entity(self, entity: EntityMetadata) -> None:
        """Register an entity in the registry.

        Args:
            entity: The entity metadata to register.
        """
        self._entities[entity.name] = entity
        logger.debug(
            "Entity registered",
            entity=entity.name,
            fields=len(entity.fields),
            domain=entity.domain,
        )

    def register_entities(self, entities: list[EntityMetadata]) -> None:
        """Register multiple entities.

        Args:
            entities: List of entity metadata objects.
        """
        for entity in entities:
            self.register_entity(entity)
        self._loaded = True
        logger.info("Entities registered", count=len(entities))

    def register_relationships(
        self, relationships: list[RelationshipMetadata]
    ) -> None:
        """Register relationships in the registry.

        Args:
            relationships: List of relationship metadata objects.
        """
        self._relationships.extend(relationships)
        logger.info("Relationships registered", count=len(relationships))

    def clear(self) -> None:
        """Clear all registered metadata. Used during reload."""
        self._entities.clear()
        self._relationships.clear()
        self._loaded = False
        logger.info("Metadata registry cleared")

    # ─── Entity Lookups ────────────────────────────────────────────────────

    def get_entity(self, name: str) -> EntityMetadata:
        """Get entity metadata by name.

        Args:
            name: Entity name (e.g., 'A_SalesOrder').

        Returns:
            EntityMetadata for the requested entity.

        Raises:
            EntityNotFoundError: If the entity is not registered.
        """
        entity = self._entities.get(name)
        if entity is None:
            # Try partial match (search for entities containing the name)
            for key, ent in self._entities.items():
                if name.lower() in key.lower():
                    return ent
            raise EntityNotFoundError(
                f"Entity '{name}' not found in metadata registry.",
                context={
                    "entity": name,
                    "available": list(self._entities.keys()),
                },
            )
        return entity

    def get_all_entities(self) -> list[EntityMetadata]:
        """Get all registered entities."""
        return list(self._entities.values())

    def get_entities_by_domain(self, domain: str) -> list[EntityMetadata]:
        """Get all entities for a specific business domain.

        Args:
            domain: Business domain (e.g., 'sales', 'purchase').

        Returns:
            List of entities in the domain.
        """
        return [
            e for e in self._entities.values()
            if e.domain.lower() == domain.lower()
        ]

    def find_entity_for_domain(self, domain: str) -> EntityMetadata | None:
        """Find the primary (header-level) entity for a domain.

        Args:
            domain: Business domain.

        Returns:
            The primary entity, or None if not found.
        """
        domain_entities = self.get_entities_by_domain(domain)
        if not domain_entities:
            return None
        # Prefer the entity with the shortest name (usually the header)
        return min(domain_entities, key=lambda e: len(e.name))

    # ─── Field Lookups ─────────────────────────────────────────────────────

    def get_field(self, entity_name: str, field_name: str) -> FieldMetadata:
        """Get field metadata for a specific entity and field.

        Args:
            entity_name: Entity name.
            field_name: Field name.

        Returns:
            FieldMetadata for the requested field.

        Raises:
            EntityNotFoundError: If the entity is not registered.
            FieldNotFoundError: If the field doesn't exist on the entity.
        """
        entity = self.get_entity(entity_name)
        field = entity.fields.get(field_name)
        if field is None:
            raise FieldNotFoundError(
                f"Field '{field_name}' not found on entity '{entity_name}'.",
                context={
                    "entity": entity_name,
                    "field": field_name,
                    "available": list(entity.fields.keys()),
                },
            )
        return field

    def get_fields_by_category(
        self, entity_name: str, category: FieldCategory
    ) -> list[FieldMetadata]:
        """Get all fields of a specific category for an entity.

        Args:
            entity_name: Entity name.
            category: Field category filter.

        Returns:
            List of matching fields.
        """
        entity = self.get_entity(entity_name)
        return [f for f in entity.fields.values() if f.category == category]

    def get_primary_key(self, entity_name: str) -> list[str]:
        """Get primary key field names for an entity.

        Args:
            entity_name: Entity name.

        Returns:
            List of primary key field names.
        """
        entity = self.get_entity(entity_name)
        return entity.primary_keys

    # ─── Business Name Resolution ──────────────────────────────────────────

    def resolve_business_name(
        self, business_name: str, domain: str | None = None
    ) -> tuple[str, str] | None:
        """Resolve a business-level name to (entity, field).

        Args:
            business_name: Business term (e.g., 'revenue', 'customer').
            domain: Optional domain to filter results.

        Returns:
            Tuple of (entity_name, field_name) or None if not found.
        """
        key = business_name.lower().strip()
        aliases = self._business_aliases.get(key, [])

        if not aliases:
            return None

        if domain:
            # Filter to matching domain
            domain_patterns = DOMAIN_ENTITY_PATTERNS.get(domain, [])
            for entity_pattern, field in aliases:
                if any(
                    entity_pattern.lower() in dp.lower()
                    for dp in domain_patterns
                ):
                    # Verify the entity and field exist
                    for ent_name in self._entities:
                        if entity_pattern.lower() in ent_name.lower():
                            if field in self._entities[ent_name].fields:
                                return (ent_name, field)

        # Return first match regardless of domain
        for entity_pattern, field in aliases:
            for ent_name in self._entities:
                if entity_pattern.lower() in ent_name.lower():
                    if field in self._entities[ent_name].fields:
                        return (ent_name, field)

        return None

    def resolve_measure(
        self, business_name: str, domain: str | None = None
    ) -> FieldMetadata | None:
        """Resolve a business name to a measure field.

        Args:
            business_name: Business term (e.g., 'revenue').
            domain: Optional domain filter.

        Returns:
            FieldMetadata for the measure, or None.
        """
        result = self.resolve_business_name(business_name, domain)
        if result:
            entity_name, field_name = result
            field = self._entities[entity_name].fields.get(field_name)
            if field and field.category == FieldCategory.MEASURE:
                return field
        return None

    def resolve_dimension(
        self, business_name: str, domain: str | None = None
    ) -> FieldMetadata | None:
        """Resolve a business name to a dimension field.

        Args:
            business_name: Business term (e.g., 'customer').
            domain: Optional domain filter.

        Returns:
            FieldMetadata for the dimension, or None.
        """
        result = self.resolve_business_name(business_name, domain)
        if result:
            entity_name, field_name = result
            field = self._entities[entity_name].fields.get(field_name)
            if field and field.category in (
                FieldCategory.DIMENSION,
                FieldCategory.TIME_DIMENSION,
            ):
                return field
        return None

    # ─── Relationship Lookups ──────────────────────────────────────────────

    def get_relationships(
        self, entity_name: str
    ) -> list[RelationshipMetadata]:
        """Get all relationships for an entity.

        Args:
            entity_name: Entity name.

        Returns:
            List of relationships where this entity is the source.
        """
        return [
            r
            for r in self._relationships
            if r.source_entity == entity_name
        ]
