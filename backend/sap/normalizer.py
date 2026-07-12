"""
SAP response normalizer — converts raw SAP JSON to Polars DataFrames.

SAP returns deeply nested JSON. This layer flattens it into consistent,
typed Polars DataFrames that the analytics engine can process uniformly.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

import polars as pl

from config.logging import get_logger
from utils.exceptions import NormalizationError

logger = get_logger(__name__)


class SAPNormalizer:
    """Normalizes SAP OData JSON responses into Polars DataFrames.

    Handles:
    - Nested JSON flattening
    - Date conversion (ISO 8601 and OData V2 /Date()/)
    - Decimal string → float conversion
    - Null value handling
    - Boolean normalization
    """

    def normalize(
        self,
        records: list[dict[str, Any]],
        fields: list[str] | None = None,
    ) -> pl.DataFrame:
        """Normalize a list of SAP records into a Polars DataFrame.

        Args:
            records: List of raw SAP JSON records.
            fields: Optional list of fields to keep (projection).

        Returns:
            Polars DataFrame with normalized data.

        Raises:
            NormalizationError: If normalization fails.
        """
        if not records:
            logger.warning("No records to normalize")
            return pl.DataFrame()

        try:
            # Flatten and normalize each record
            normalized = [self._normalize_record(r) for r in records]

            # Create DataFrame
            df = pl.DataFrame(normalized)

            # Project to requested fields only
            if fields:
                available = set(df.columns)
                selected = [f for f in fields if f in available]
                if selected:
                    df = df.select(selected)

            logger.debug(
                "Normalization complete",
                rows=df.height,
                columns=df.width,
            )

            return df

        except Exception as e:
            raise NormalizationError(
                f"Failed to normalize SAP response: {e}",
                context={"record_count": len(records)},
            ) from e

    def _normalize_record(self, record: dict[str, Any]) -> dict[str, Any]:
        """Normalize a single SAP record.

        Args:
            record: Raw SAP JSON record.

        Returns:
            Normalized record dict.
        """
        normalized: dict[str, Any] = {}

        for key, value in record.items():
            # Skip OData metadata fields
            if key.startswith("__") or key.startswith("@odata"):
                continue

            # Skip nested navigation objects (handle via $expand)
            if isinstance(value, dict):
                # Check if it's a deferred link
                if "__deferred" in value or "results" in value:
                    continue
                # Flatten simple nested objects
                for nested_key, nested_val in value.items():
                    if not nested_key.startswith("__"):
                        normalized[f"{key}_{nested_key}"] = self._normalize_value(
                            nested_val
                        )
                continue

            if isinstance(value, list):
                # Skip nested collections
                continue

            normalized[key] = self._normalize_value(value)

        return normalized

    def _normalize_value(self, value: Any) -> Any:
        """Normalize a single value.

        Handles type conversion for dates, decimals, booleans, and nulls.

        Args:
            value: Raw value from SAP.

        Returns:
            Normalized Python value.
        """
        if value is None:
            return None

        if isinstance(value, bool):
            return value

        if isinstance(value, str):
            # Try to convert decimal strings
            if self._looks_like_decimal(value):
                try:
                    return float(Decimal(value))
                except (InvalidOperation, ValueError):
                    pass

            # Try to parse OData V2 /Date(...)/ format
            if value.startswith("/Date("):
                return self._parse_odata_v2_date(value)

            # Try ISO date
            if len(value) == 10 and value[4:5] == "-" and value[7:8] == "-":
                try:
                    return date.fromisoformat(value)
                except ValueError:
                    pass

            # Try ISO datetime
            if "T" in value and len(value) > 10:
                try:
                    return datetime.fromisoformat(
                        value.replace("Z", "+00:00")
                    )
                except ValueError:
                    pass

            return value

        if isinstance(value, (int, float)):
            return value

        return value

    def _looks_like_decimal(self, value: str) -> bool:
        """Check if a string looks like a decimal number.

        Args:
            value: String to check.

        Returns:
            True if the string looks numeric.
        """
        if not value:
            return False
        stripped = value.strip()
        if not stripped:
            return False
        # Check for numeric format: optional sign, digits, optional decimal
        first_char = stripped[0]
        if first_char not in "0123456789+-." :
            return False
        try:
            float(stripped)
            return True
        except ValueError:
            return False

    def _parse_odata_v2_date(self, value: str) -> date | None:
        """Parse OData V2 /Date(...)/ format.

        Args:
            value: OData V2 date string.

        Returns:
            Python date or None.
        """
        try:
            ms_str = value[6:-2]  # Strip /Date( and )/
            # Handle timezone offset
            ms_str = ms_str.split("+")[0].split("-")[0]
            ms = int(ms_str)
            return datetime.utcfromtimestamp(ms / 1000).date()
        except (ValueError, IndexError):
            return None
