"""Check which fields exist on which entity types in the SAP metadata."""
import re

with open("data/sample_metadata/sales_order_metadata.xml", "r") as f:
    content = f.read()

# Find entity types
types = re.findall(r'EntityType\s+Name="([^"]+)"', content)
print("Entity Types found:", types)

# Now find which entity has which fields by looking at the parsed metadata
# Let's check the actual registered entities
import sys
sys.path.insert(0, ".")
from metadata.registry import MetadataRegistry
from metadata.parser import MetadataParser

parser = MetadataParser()
registry = MetadataRegistry()

# Parse sales order metadata
with open("data/sample_metadata/sales_order_metadata.xml", "r") as f:
    xml_content = f.read()
entities, relationships = parser.parse(xml_content, domain="sales")
registry.register_entities(entities)

print(f"\nRegistered {len(entities)} entities:")
for e in entities:
    print(f"\n  Entity: {e.name} (set: {e.entity_set})")
    measures = [f.name for f in e.fields.values() if f.category.value == "measure"]
    dims = [f.name for f in e.fields.values() if f.category.value == "dimension"]
    currency_fields = [f.name for f in e.fields.values() if "curr" in f.name.lower()]
    print(f"    Measures: {measures}")
    print(f"    Dimensions: {dims}")
    print(f"    Currency fields: {currency_fields}")

# Check what resolve_business_name returns
print("\n--- Business Name Resolution ---")
for name in ["revenue", "sales volume", "product", "customer", "quantity"]:
    result = registry.resolve_business_name(name, "sales")
    print(f"  '{name}' -> {result}")
