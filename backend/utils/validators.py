"""
Validation utilities for the Analytical Agentic AI platform.

Provides input validation and DataFrame validation to ensure data
quality before analytical operations. If validation fails, returns
structured errors — never continues with invalid data.
"""

from __future__ import annotations

from typing import Any

import polars as pl

from utils.exceptions import DataValidationError


def validate_non_empty(value: str, field_name: str) -> str:
    """Validate that a string value is non-empty.

    Args:
        value: The string to validate.
        field_name: Name of the field (for error messages).

    Returns:
        The stripped string value.

    Raises:
        DataValidationError: If the value is empty or whitespace-only.
    """
    stripped = value.strip()
    if not stripped:
        raise DataValidationError(
            f"{field_name} must not be empty.",
            context={"field": field_name},
        )
    return stripped


def validate_positive_int(value: int, field_name: str) -> int:
    """Validate that an integer is positive.

    Args:
        value: The integer to validate.
        field_name: Name of the field.

    Returns:
        The validated value.

    Raises:
        DataValidationError: If value is not positive.
    """
    if value <= 0:
        raise DataValidationError(
            f"{field_name} must be a positive integer, got {value}.",
            context={"field": field_name, "value": value},
        )
    return value


def validate_dataframe(
    df: pl.DataFrame,
    required_columns: list[str] | None = None,
    min_rows: int = 0,
    name: str = "DataFrame",
) -> pl.DataFrame:
    """Validate a Polars DataFrame before analytical processing.

    Args:
        df: The DataFrame to validate.
        required_columns: List of columns that must be present.
        min_rows: Minimum number of rows required.
        name: Name of the dataset (for error messages).

    Returns:
        The validated DataFrame.

    Raises:
        DataValidationError: If validation fails.
    """
    if df is None:
        raise DataValidationError(
            f"{name} is None — expected a valid DataFrame.",
            context={"name": name},
        )

    if df.is_empty() and min_rows > 0:
        raise DataValidationError(
            f"{name} is empty — expected at least {min_rows} rows.",
            context={"name": name, "min_rows": min_rows, "actual_rows": 0},
        )

    if df.height < min_rows:
        raise DataValidationError(
            f"{name} has {df.height} rows — expected at least {min_rows}.",
            context={
                "name": name,
                "min_rows": min_rows,
                "actual_rows": df.height,
            },
        )

    if required_columns:
        missing = set(required_columns) - set(df.columns)
        if missing:
            raise DataValidationError(
                f"{name} is missing required columns: {sorted(missing)}.",
                context={
                    "name": name,
                    "missing_columns": sorted(missing),
                    "available_columns": df.columns,
                },
            )

    return df


def validate_dict_keys(
    data: dict[str, Any],
    required_keys: list[str],
    name: str = "data",
) -> dict[str, Any]:
    """Validate that a dictionary contains all required keys.

    Args:
        data: The dictionary to validate.
        required_keys: Keys that must be present.
        name: Name of the data (for error messages).

    Returns:
        The validated dictionary.

    Raises:
        DataValidationError: If required keys are missing.
    """
    missing = set(required_keys) - set(data.keys())
    if missing:
        raise DataValidationError(
            f"{name} is missing required keys: {sorted(missing)}.",
            context={
                "name": name,
                "missing_keys": sorted(missing),
                "available_keys": list(data.keys()),
            },
        )
    return data
