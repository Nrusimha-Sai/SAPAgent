"""
Field classifier for the Analytical Agentic AI platform.

Automatically classifies SAP entity fields into analytical categories
(Measure, Dimension, Time Dimension, Status, Identifier, Attribute)
based on OData data types and field name patterns.

This is the intelligence that enables metadata-driven planning without
hardcoded field mappings. Classification rules are extensible.
"""

from __future__ import annotations

import re

from config.constants import FieldCategory
from metadata.models import FieldMetadata


# ─── Name Pattern Rules ───────────────────────────────────────────────────────
# Patterns are checked in order. First match wins.

# Patterns that indicate a MEASURE field
_MEASURE_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(?i)(amount|net\s*amount|gross\s*amount)", re.IGNORECASE),
    re.compile(r"(?i)(total\s*net|total\s*gross|total\s*amount)", re.IGNORECASE),
    re.compile(r"(?i)(price|net\s*price|unit\s*price|list\s*price)", re.IGNORECASE),
    re.compile(r"(?i)(quantity|qty|order\s*quantity)", re.IGNORECASE),
    re.compile(r"(?i)(value|net\s*value|order\s*value)", re.IGNORECASE),
    re.compile(r"(?i)(cost|weight|volume|tax|discount|freight)", re.IGNORECASE),
    re.compile(r"(?i)(spend|revenue|profit|margin|budget)", re.IGNORECASE),
]

# Patterns that indicate a TIME_DIMENSION field
_TIME_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(?i)(date|datetime|time\s*stamp)", re.IGNORECASE),
    re.compile(r"(?i)(created\s*at|changed\s*at|modified\s*at)", re.IGNORECASE),
    re.compile(r"(?i)(creation\s*date|change\s*date|delivery\s*date)", re.IGNORECASE),
    re.compile(r"(?i)(requested\s*date|valid\s*from|valid\s*to)", re.IGNORECASE),
    re.compile(r"(?i)(posting\s*date|document\s*date|billing\s*date)", re.IGNORECASE),
]

# Patterns that indicate a STATUS field
_STATUS_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(?i)(status|sts)$", re.IGNORECASE),
    re.compile(r"(?i)(overall\s*status|delivery\s*status)", re.IGNORECASE),
    re.compile(r"(?i)(billing\s*status|approval\s*status)", re.IGNORECASE),
    re.compile(r"(?i)(completion\s*status|credit\s*status)", re.IGNORECASE),
    re.compile(r"(?i)(processing\s*status|release\s*status)", re.IGNORECASE),
    re.compile(r"(?i)(is\s*blocked|is\s*rejected|is\s*completed)", re.IGNORECASE),
    re.compile(r"(?i)(is\s*deleted|is\s*cancelled|is\s*released)", re.IGNORECASE),
]

# Patterns that indicate a DIMENSION field (business grouping field)
_DIMENSION_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(?i)(customer|sold\s*to|ship\s*to|bill\s*to|payer)", re.IGNORECASE),
    re.compile(r"(?i)(vendor|supplier|partner)", re.IGNORECASE),
    re.compile(r"(?i)(material|product|article)", re.IGNORECASE),
    re.compile(r"(?i)(plant|storage\s*location|warehouse)", re.IGNORECASE),
    re.compile(r"(?i)(sales\s*org|purchase\s*org|company\s*code)", re.IGNORECASE),
    re.compile(r"(?i)(distribution\s*channel|division)", re.IGNORECASE),
    re.compile(r"(?i)(region|country|city|district)", re.IGNORECASE),
    re.compile(r"(?i)(sales\s*office|sales\s*group)", re.IGNORECASE),
    re.compile(r"(?i)(cost\s*center|profit\s*center)", re.IGNORECASE),
    re.compile(r"(?i)(category|group|type|class|segment)", re.IGNORECASE),
]

# OData types that are numeric (potential measures)
_NUMERIC_TYPES: set[str] = {
    "Edm.Decimal",
    "Edm.Double",
    "Edm.Single",
    "Edm.Int16",
    "Edm.Int32",
    "Edm.Int64",
}

# OData types that are date/time
_DATE_TYPES: set[str] = {
    "Edm.Date",
    "Edm.DateTimeOffset",
    "Edm.DateTime",
    "Edm.TimeOfDay",
}


def classify_field(field: FieldMetadata) -> FieldCategory:
    """Classify a field into an analytical category.

    Classification follows a priority order:
    1. Key fields → IDENTIFIER
    2. Date/time types + name patterns → TIME_DIMENSION
    3. Status name patterns → STATUS
    4. Numeric types + measure name patterns → MEASURE
    5. Dimension name patterns → DIMENSION
    6. Remaining numeric fields without clear measure patterns → ATTRIBUTE
    7. Everything else → ATTRIBUTE

    Args:
        field: The field metadata to classify.

    Returns:
        The determined FieldCategory.
    """
    name = field.name
    data_type = field.data_type

    # Rule 1: Primary key fields are identifiers
    if field.is_key:
        return FieldCategory.IDENTIFIER

    # Rule 2: Date/time types
    if data_type in _DATE_TYPES:
        return FieldCategory.TIME_DIMENSION

    # Rule 3: Date-like name patterns (even if type is string)
    if _matches_any(name, _TIME_PATTERNS):
        return FieldCategory.TIME_DIMENSION

    # Rule 4: Status patterns
    if _matches_any(name, _STATUS_PATTERNS):
        return FieldCategory.STATUS

    # Rule 5: Numeric type + measure name pattern → MEASURE
    if data_type in _NUMERIC_TYPES and _matches_any(name, _MEASURE_PATTERNS):
        return FieldCategory.MEASURE

    # Rule 6: Dimension name patterns
    if _matches_any(name, _DIMENSION_PATTERNS):
        return FieldCategory.DIMENSION

    # Rule 7: Remaining numeric fields that look like quantities/amounts
    # but didn't match explicit measure patterns
    if data_type in _NUMERIC_TYPES:
        # Check for generic numeric field names
        camel_words = _camel_to_words(name).lower()
        if any(
            kw in camel_words
            for kw in ("amount", "price", "quantity", "value", "cost", "total", "net", "gross")
        ):
            return FieldCategory.MEASURE

    # Rule 8: String fields with dimension-like characteristics
    if data_type == "Edm.String":
        # Short codes (2-20 chars) that aren't keys could be dimensions
        if field.max_length and 2 <= field.max_length <= 20:
            # Check if this looks like a coded dimension
            camel_words = _camel_to_words(name).lower()
            if any(
                kw in camel_words
                for kw in (
                    "org", "code", "party", "partner", "group",
                    "type", "category", "channel", "office",
                )
            ):
                return FieldCategory.DIMENSION

    # Default: ATTRIBUTE
    return FieldCategory.ATTRIBUTE


def _matches_any(name: str, patterns: list[re.Pattern[str]]) -> bool:
    """Check if a field name matches any pattern in the list.

    Converts camelCase to space-separated words for matching.

    Args:
        name: The field name (camelCase).
        patterns: List of compiled regex patterns.

    Returns:
        True if any pattern matches.
    """
    # Match against both raw name and space-separated version
    words = _camel_to_words(name)
    return any(p.search(name) or p.search(words) for p in patterns)


def _camel_to_words(name: str) -> str:
    """Convert camelCase or PascalCase to space-separated words.

    Examples:
        TotalNetAmount → Total Net Amount
        SoldToParty → Sold To Party
        SalesOrderDate → Sales Order Date
        OverallDeliveryStatus → Overall Delivery Status

    Args:
        name: The camelCase string.

    Returns:
        Space-separated words.
    """
    # Insert space before uppercase letters preceded by lowercase
    result = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
    # Insert space before uppercase letters followed by lowercase
    # (handles sequences like 'HTTPClient' → 'HTTP Client')
    result = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", result)
    return result


def generate_display_name(name: str) -> str:
    """Generate a human-readable display name from a SAP field name.

    Removes common SAP prefixes (A_, to_, _) and converts camelCase
    to title-cased words.

    Args:
        name: The SAP property name.

    Returns:
        Human-readable display name.
    """
    # Remove common SAP prefixes
    clean = name
    for prefix in ("A_", "to_", "I_", "C_"):
        if clean.startswith(prefix):
            clean = clean[len(prefix):]
            break

    # Remove leading underscores
    clean = clean.lstrip("_")

    # Convert camelCase to words
    words = _camel_to_words(clean)

    return words.strip()
