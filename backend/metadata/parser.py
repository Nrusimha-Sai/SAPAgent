"""
SAP OData $metadata XML parser.

Parses OData V4 (and V2) $metadata documents and constructs the internal
metadata model. This is a pure transformation layer — XML to Python objects.
No business logic, no analytics, no hardcoded field knowledge.

Supports:
- EntityType extraction (properties, keys, navigation)
- EntitySet extraction
- Association/NavigationProperty parsing
- Data type, nullable, precision, scale extraction
"""

from __future__ import annotations

from lxml import etree

from config.logging import get_logger
from metadata.field_classifier import classify_field, generate_display_name
from metadata.models import (
    EntityMetadata,
    FieldMetadata,
    NavigationPropertyMetadata,
    RelationshipMetadata,
)
from utils.exceptions import MetadataParseError

logger = get_logger(__name__)

# ─── OData XML Namespaces ──────────────────────────────────────────────────────
# These cover both OData V4 (CSDL) and V2 (Atom/EDMX) formats.

_NAMESPACES = {
    "edmx": "http://docs.oasis-open.org/odata/ns/edmx",
    "edm": "http://docs.oasis-open.org/odata/ns/edm",
    # V2 fallbacks
    "edmx2": "http://schemas.microsoft.com/ado/2007/06/edmx",
    "edm2": "http://schemas.microsoft.com/ado/2008/09/edm",
    "edm3": "http://schemas.microsoft.com/ado/2009/11/edm",
    # SAP-specific extensions
    "sap": "http://www.sap.com/Protocols/SAPData",
}


class MetadataParser:
    """Parser for SAP OData $metadata XML documents.

    Transforms raw $metadata XML into structured EntityMetadata and
    RelationshipMetadata objects for consumption by the registries.

    Usage:
        parser = MetadataParser()
        entities, relationships = parser.parse(xml_content, domain="sales")
    """

    def parse(
        self,
        xml_content: str,
        domain: str = "",
    ) -> tuple[list[EntityMetadata], list[RelationshipMetadata]]:
        """Parse a $metadata XML document.

        Args:
            xml_content: Raw XML string of the $metadata document.
            domain: Business domain label (e.g., 'sales', 'purchase').

        Returns:
            Tuple of (entities, relationships).

        Raises:
            MetadataParseError: If XML parsing fails.
        """
        try:
            # Parse XML
            root = etree.fromstring(xml_content.encode("utf-8"))
        except etree.XMLSyntaxError as e:
            raise MetadataParseError(
                f"Failed to parse $metadata XML: {e}",
                context={"domain": domain},
            ) from e

        # Detect namespace version
        ns = self._detect_namespaces(root)

        # Extract schemas
        schemas = root.findall(f".//{{{ns['edm']}}}Schema")
        if not schemas:
            raise MetadataParseError(
                "No Schema element found in $metadata XML.",
                context={"domain": domain},
            )

        entities: list[EntityMetadata] = []
        relationships: list[RelationshipMetadata] = []

        for schema in schemas:
            namespace = schema.get("Namespace", "")

            # Parse EntityTypes
            entity_types = self._parse_entity_types(schema, ns, namespace, domain)

            # Parse EntitySets and map to EntityTypes
            entity_sets = self._parse_entity_sets(schema, ns, namespace)

            # Map entity sets to entity types
            for entity in entity_types:
                entity_set_name = entity_sets.get(
                    f"{namespace}.{entity.name}", entity.name
                )
                entity.entity_set = entity_set_name

            entities.extend(entity_types)

            # Parse Navigation Properties into relationships
            rels = self._parse_relationships(schema, ns, namespace, entity_types)
            relationships.extend(rels)

        logger.info(
            "Metadata parsed successfully",
            domain=domain,
            entities=len(entities),
            relationships=len(relationships),
        )

        return entities, relationships

    def _detect_namespaces(self, root: etree._Element) -> dict[str, str]:
        """Detect whether this is V4 or V2 metadata and return namespace map."""
        nsmap = root.nsmap or {}

        # Check for V4 namespace
        for uri in nsmap.values():
            if "oasis-open.org" in str(uri):
                return {
                    "edmx": "http://docs.oasis-open.org/odata/ns/edmx",
                    "edm": "http://docs.oasis-open.org/odata/ns/edm",
                }

        # Check for V2/V3 namespace in any schema child
        for child in root.iter():
            tag_ns = etree.QName(child).namespace or ""
            if "schemas.microsoft.com/ado/2009/11/edm" in tag_ns:
                return {
                    "edmx": "http://schemas.microsoft.com/ado/2007/06/edmx",
                    "edm": "http://schemas.microsoft.com/ado/2009/11/edm",
                }
            if "schemas.microsoft.com/ado/2008/09/edm" in tag_ns:
                return {
                    "edmx": "http://schemas.microsoft.com/ado/2007/06/edmx",
                    "edm": "http://schemas.microsoft.com/ado/2008/09/edm",
                }

        # Default to V4
        return {
            "edmx": "http://docs.oasis-open.org/odata/ns/edmx",
            "edm": "http://docs.oasis-open.org/odata/ns/edm",
        }

    def _parse_entity_types(
        self,
        schema: etree._Element,
        ns: dict[str, str],
        namespace: str,
        domain: str,
    ) -> list[EntityMetadata]:
        """Parse all EntityType elements from a schema."""
        entities: list[EntityMetadata] = []
        edm_ns = ns["edm"]

        for et in schema.findall(f"{{{edm_ns}}}EntityType"):
            entity_name = et.get("Name", "")
            if not entity_name:
                continue

            # Parse primary keys
            keys: list[str] = []
            key_elem = et.find(f"{{{edm_ns}}}Key")
            if key_elem is not None:
                for prop_ref in key_elem.findall(f"{{{edm_ns}}}PropertyRef"):
                    key_name = prop_ref.get("Name", "")
                    if key_name:
                        keys.append(key_name)

            # Parse properties
            fields: dict[str, FieldMetadata] = {}
            for prop in et.findall(f"{{{edm_ns}}}Property"):
                field = self._parse_property(prop, entity_name, keys)
                if field:
                    fields[field.name] = field

            # Parse navigation properties
            nav_props: list[NavigationPropertyMetadata] = []
            for nav in et.findall(f"{{{edm_ns}}}NavigationProperty"):
                nav_meta = self._parse_navigation_property(
                    nav, entity_name, namespace
                )
                if nav_meta:
                    nav_props.append(nav_meta)

            entity = EntityMetadata(
                name=entity_name,
                entity_set=entity_name,  # Will be overwritten by EntitySet mapping
                display_name=generate_display_name(entity_name),
                domain=domain,
                primary_keys=keys,
                fields=fields,
                navigation_properties=nav_props,
            )

            entities.append(entity)

        return entities

    def _parse_property(
        self,
        prop_elem: etree._Element,
        entity_name: str,
        keys: list[str],
    ) -> FieldMetadata | None:
        """Parse a single Property element into FieldMetadata."""
        name = prop_elem.get("Name", "")
        if not name:
            return None

        data_type = prop_elem.get("Type", "Edm.String")
        nullable_str = prop_elem.get("Nullable", "true")
        nullable = nullable_str.lower() != "false"

        max_length = None
        ml_str = prop_elem.get("MaxLength")
        if ml_str and ml_str.isdigit():
            max_length = int(ml_str)

        precision = None
        prec_str = prop_elem.get("Precision")
        if prec_str and prec_str.isdigit():
            precision = int(prec_str)

        scale = None
        scale_str = prop_elem.get("Scale")
        if scale_str and scale_str.isdigit():
            scale = int(scale_str)

        is_key = name in keys

        field = FieldMetadata(
            name=name,
            entity=entity_name,
            display_name=generate_display_name(name),
            data_type=data_type,
            nullable=nullable,
            max_length=max_length,
            precision=precision,
            scale=scale,
            is_key=is_key,
        )

        # Auto-classify the field
        field.category = classify_field(field)

        return field

    def _parse_navigation_property(
        self,
        nav_elem: etree._Element,
        source_entity: str,
        namespace: str,
    ) -> NavigationPropertyMetadata | None:
        """Parse a NavigationProperty element."""
        name = nav_elem.get("Name", "")
        if not name:
            return None

        # V4: Type attribute contains the target
        target_type = nav_elem.get("Type", "")
        is_collection = False

        if target_type.startswith("Collection("):
            is_collection = True
            target_type = target_type[len("Collection("):-1]

        # Strip namespace prefix
        target_entity = target_type.split(".")[-1] if target_type else ""

        # V2: uses Relationship attribute (handled differently)
        if not target_entity:
            relationship = nav_elem.get("Relationship", "")
            target_entity = relationship.split(".")[-1] if relationship else name

        if not target_entity:
            return None

        return NavigationPropertyMetadata(
            name=name,
            source_entity=source_entity,
            target_entity=target_entity,
            is_collection=is_collection,
        )

    def _parse_entity_sets(
        self,
        schema: etree._Element,
        ns: dict[str, str],
        namespace: str,
    ) -> dict[str, str]:
        """Parse EntitySet elements and map qualified type names to set names.

        Returns:
            Dict mapping 'Namespace.EntityTypeName' → 'EntitySetName'.
        """
        edm_ns = ns["edm"]
        entity_sets: dict[str, str] = {}

        # EntityContainer can be in Schema
        for container in schema.findall(f"{{{edm_ns}}}EntityContainer"):
            for es in container.findall(f"{{{edm_ns}}}EntitySet"):
                set_name = es.get("Name", "")
                entity_type = es.get("EntityType", "")
                if set_name and entity_type:
                    entity_sets[entity_type] = set_name
                    # Also map without namespace
                    short_type = entity_type.split(".")[-1]
                    entity_sets[f"{namespace}.{short_type}"] = set_name

        return entity_sets

    def _parse_relationships(
        self,
        schema: etree._Element,
        ns: dict[str, str],
        namespace: str,
        entities: list[EntityMetadata],
    ) -> list[RelationshipMetadata]:
        """Extract relationships from navigation properties."""
        relationships: list[RelationshipMetadata] = []

        for entity in entities:
            for nav in entity.navigation_properties:
                rel = RelationshipMetadata(
                    source_entity=entity.name,
                    target_entity=nav.target_entity,
                    navigation_property=nav.name,
                    cardinality="1:*" if nav.is_collection else "1:1",
                )
                relationships.append(rel)

        return relationships
