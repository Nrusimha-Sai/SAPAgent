import os
from metadata.registry import MetadataRegistry
from metadata.parser import MetadataParser

def generate_md():
    registry = MetadataRegistry()
    parser = MetadataParser()
    
    # Load the XML files
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data", "sample_metadata")
    xml_files = [f for f in os.listdir(data_dir) if f.endswith('.xml')]
    for file in xml_files:
        domain = "sales" if "sales" in file.lower() else "purchase"
        with open(os.path.join(data_dir, file), "r", encoding="utf-8") as f:
            entities, rels = parser.parse(f.read(), domain=domain)
            registry.register_entities(entities)
        
    md_path = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "sap_metadata.md")
    
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# SAP OData Metadata Documentation\n\n")
        f.write("This document summarizes the entities and fields discovered from the live SAP S/4HANA OData metadata.\n\n")
        
        for entity_name, entity in sorted(registry._entities.items()):
            f.write(f"## Entity: `{entity_name}`\n")
            f.write(f"- **Primary Key**: `{', '.join(entity.primary_keys)}`\n\n")
            
            f.write("### Properties\n")
            f.write("| Property Name | Type | Nullable | Max Length |\n")
            f.write("| --- | --- | --- | --- |\n")
            for prop in sorted(entity.fields.values(), key=lambda p: p.name):
                nullable = "Yes" if prop.nullable else "No"
                max_len = prop.max_length if prop.max_length else "-"
                f.write(f"| {prop.name} | `{prop.data_type}` | {nullable} | {max_len} |\n")
            f.write("\n")
            
            if entity.navigation_properties:
                f.write("### Navigation Properties\n")
                f.write("| Navigation Property | Target Entity | Is Collection |\n")
                f.write("| --- | --- | --- |\n")
                for nav in sorted(entity.navigation_properties, key=lambda n: n.name):
                    coll = "Yes" if nav.is_collection else "No"
                    f.write(f"| {nav.name} | `{nav.target_entity}` | {coll} |\n")
                f.write("\n")
            f.write("---\n\n")
            
    print(f"Generated metadata documentation at {md_path}")

if __name__ == "__main__":
    generate_md()
