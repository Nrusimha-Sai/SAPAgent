"""
Metadata data models for the Analytical Agentic AI platform.

These Pydantic models represent the internal metadata structure derived
from SAP OData $metadata XML. Every module obtains metadata through these
models via the registries — no module reads XML directly.

Models defined here:
- FieldMetadata: Property-level metadata with type, nullable, precision
- NavigationPropertyMetadata: Navigation property between entities
- EntityMetadata: Entity-level metadata with fields, keys, navigation
- RelationshipMetadata: Relationship between two entities
- FieldCapability: Analytical capabilities for a classified field
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from config.constants import AnalyticalOperation, FieldCategory


class FieldMetadata(BaseModel):
    """Metadata for a single property (field) of an SAP entity.

    Contains the raw OData type information plus the analytical
    classification assigned by the field classifier.
    """

    name: str = Field(..., description="SAP property name (e.g., 'TotalNetAmount')")
    entity: str = Field(..., description="Parent entity name (e.g., 'SalesOrder')")
    display_name: str = Field(
        default="",
        description=(
            "Human-readable display name. Defaults to the SAP property "
            "name with camelCase split into words."
        ),
    )
    data_type: str = Field(
        ..., description="OData data type (e.g., 'Edm.Decimal', 'Edm.String')"
    )
    nullable: bool = Field(default=True, description="Whether the field can be null")
    max_length: int | None = Field(
        default=None, description="Maximum string length (Edm.String only)"
    )
    precision: int | None = Field(
        default=None, description="Numeric precision (Edm.Decimal only)"
    )
    scale: int | None = Field(
        default=None, description="Numeric scale (Edm.Decimal only)"
    )
    category: FieldCategory = Field(
        default=FieldCategory.ATTRIBUTE,
        description="Analytical classification category",
    )
    is_key: bool = Field(default=False, description="Whether this is a primary key field")

    def __hash__(self) -> int:
        return hash((self.entity, self.name))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, FieldMetadata):
            return NotImplemented
        return self.entity == other.entity and self.name == other.name


class NavigationPropertyMetadata(BaseModel):
    """Metadata for a navigation property between SAP entities.

    Represents an OData navigation property (e.g., SalesOrder → SalesOrderItem).
    """

    name: str = Field(
        ..., description="Navigation property name (e.g., '_Item', 'to_Items')"
    )
    source_entity: str = Field(
        ..., description="Source entity (e.g., 'SalesOrder')"
    )
    target_entity: str = Field(
        ..., description="Target entity (e.g., 'SalesOrderItem')"
    )
    is_collection: bool = Field(
        default=True,
        description="True if 1-to-many, False if 1-to-1",
    )


class EntityMetadata(BaseModel):
    """Metadata for a single SAP entity (EntityType + EntitySet).

    Contains the complete structural definition of an SAP entity
    including all fields, primary keys, and navigation properties.
    """

    name: str = Field(
        ..., description="Entity type name (e.g., 'A_SalesOrder')"
    )
    entity_set: str = Field(
        ..., description="Entity set name for OData queries (e.g., 'A_SalesOrder')"
    )
    display_name: str = Field(
        default="",
        description="Human-readable name (e.g., 'Sales Order')",
    )
    domain: str = Field(
        default="",
        description="Business domain (e.g., 'sales', 'purchase')",
    )
    primary_keys: list[str] = Field(
        default_factory=list,
        description="List of primary key field names",
    )
    fields: dict[str, FieldMetadata] = Field(
        default_factory=dict,
        description="Map of field name → FieldMetadata",
    )
    navigation_properties: list[NavigationPropertyMetadata] = Field(
        default_factory=list,
        description="List of navigation properties",
    )
    parent_entity: str | None = Field(
        default=None,
        description="Parent entity name (if this is a child entity)",
    )
    child_entities: list[str] = Field(
        default_factory=list,
        description="List of child entity names",
    )

    def get_field(self, field_name: str) -> FieldMetadata | None:
        """Look up a field by name.

        Args:
            field_name: The field name to look up.

        Returns:
            FieldMetadata if found, None otherwise.
        """
        return self.fields.get(field_name)

    def get_measures(self) -> list[FieldMetadata]:
        """Get all measure fields for this entity."""
        return [
            f for f in self.fields.values()
            if f.category == FieldCategory.MEASURE
        ]

    def get_dimensions(self) -> list[FieldMetadata]:
        """Get all dimension fields for this entity."""
        return [
            f for f in self.fields.values()
            if f.category == FieldCategory.DIMENSION
        ]

    def get_time_dimensions(self) -> list[FieldMetadata]:
        """Get all time dimension fields for this entity."""
        return [
            f for f in self.fields.values()
            if f.category == FieldCategory.TIME_DIMENSION
        ]

    def get_status_fields(self) -> list[FieldMetadata]:
        """Get all status fields for this entity."""
        return [
            f for f in self.fields.values()
            if f.category == FieldCategory.STATUS
        ]


class RelationshipMetadata(BaseModel):
    """Metadata for a relationship between two SAP entities.

    Represents a navigable relationship including cardinality
    and the referential constraint keys.
    """

    source_entity: str = Field(..., description="Source entity name")
    target_entity: str = Field(..., description="Target entity name")
    navigation_property: str = Field(
        ..., description="Name of the navigation property"
    )
    cardinality: str = Field(
        default="1:*",
        description="Relationship cardinality ('1:1', '1:*', '*:*')",
    )
    referential_keys: dict[str, str] = Field(
        default_factory=dict,
        description=(
            "Mapping of source key → target key "
            "(e.g., {'SalesOrder': 'SalesOrder'})"
        ),
    )


class FieldCapability(BaseModel):
    """Analytical capabilities for a classified field.

    Produced by the Capability Registry. Consumed by the Query Planner
    to determine which analytical operations are valid for a field.
    """

    field_name: str = Field(..., description="SAP field name")
    entity: str = Field(..., description="Entity the field belongs to")
    category: FieldCategory = Field(
        ..., description="Field classification category"
    )
    supported_operations: list[AnalyticalOperation] = Field(
        default_factory=list,
        description="List of supported analytical operations",
    )
    is_primary_measure: bool = Field(
        default=False,
        description=(
            "True if this is the primary measure for its entity "
            "(e.g., TotalNetAmount for SalesOrder)"
        ),
    )
    business_aliases: list[str] = Field(
        default_factory=list,
        description=(
            "Business-level aliases for natural language resolution "
            "(e.g., ['revenue', 'sales amount'] for TotalNetAmount)"
        ),
    )
