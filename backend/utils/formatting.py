"""
Formatting utilities for the Analytical Agentic AI platform.

Provides consistent formatting for numbers, currencies, percentages,
and large values across all business responses.
"""

from __future__ import annotations

from decimal import Decimal


def format_currency(
    value: float | Decimal,
    currency: str = "USD",
    decimals: int = 2,
) -> str:
    """Format a numeric value as currency.

    Args:
        value: The numeric value.
        currency: Currency code (e.g., 'USD', 'EUR').
        decimals: Number of decimal places.

    Returns:
        Formatted currency string (e.g., '$1,245,000.00').
    """
    symbols = {
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "JPY": "¥",
        "INR": "₹",
    }
    symbol = symbols.get(currency, currency + " ")
    formatted = f"{float(value):,.{decimals}f}"
    return f"{symbol}{formatted}"


def format_number(value: float | int | Decimal, decimals: int = 2) -> str:
    """Format a number with thousands separators.

    Args:
        value: The numeric value.
        decimals: Number of decimal places.

    Returns:
        Formatted number string (e.g., '1,245,000.00').
    """
    if isinstance(value, int):
        return f"{value:,}"
    return f"{float(value):,.{decimals}f}"


def format_percentage(value: float | Decimal, decimals: int = 1) -> str:
    """Format a value as a percentage.

    Args:
        value: The percentage value (e.g., 12.4 means 12.4%).
        decimals: Number of decimal places.

    Returns:
        Formatted percentage string (e.g., '12.4%').
    """
    return f"{float(value):.{decimals}f}%"


def format_growth(value: float | Decimal, decimals: int = 1) -> str:
    """Format a growth/change value with sign indicator.

    Args:
        value: The growth percentage.
        decimals: Number of decimal places.

    Returns:
        Formatted growth string (e.g., '+12.4%' or '-5.2%').
    """
    sign = "+" if value > 0 else ""
    return f"{sign}{float(value):.{decimals}f}%"


def format_large_number(value: float | int | Decimal) -> str:
    """Format a large number in human-readable abbreviated form.

    Args:
        value: The numeric value.

    Returns:
        Abbreviated string (e.g., '1.2M', '3.5B', '450K').
    """
    abs_val = abs(float(value))
    sign = "-" if float(value) < 0 else ""

    if abs_val >= 1_000_000_000:
        return f"{sign}{abs_val / 1_000_000_000:.1f}B"
    elif abs_val >= 1_000_000:
        return f"{sign}{abs_val / 1_000_000:.1f}M"
    elif abs_val >= 1_000:
        return f"{sign}{abs_val / 1_000:.1f}K"
    else:
        return f"{sign}{abs_val:.0f}"


def truncate_string(value: str, max_length: int = 50) -> str:
    """Truncate a string to a maximum length with ellipsis.

    Args:
        value: The string to truncate.
        max_length: Maximum allowed length.

    Returns:
        Truncated string with '...' if needed.
    """
    if len(value) <= max_length:
        return value
    return value[: max_length - 3] + "..."
