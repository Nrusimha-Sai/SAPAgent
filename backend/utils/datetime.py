"""
Date and time utilities for the Analytical Agentic AI platform.

Resolves relative time periods (this_month, last_quarter, etc.) into
concrete date ranges. Provides OData-formatted date strings for SAP
$filter expressions.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import NamedTuple

from config.constants import TimePeriod


class DateRange(NamedTuple):
    """A concrete date range with start (inclusive) and end (inclusive)."""

    start: date
    end: date


def resolve_period(period: TimePeriod, reference: date | None = None) -> DateRange:
    """Resolve a relative time period into a concrete date range.

    Args:
        period: The relative time period to resolve.
        reference: Reference date (defaults to today).

    Returns:
        A DateRange with start and end dates (inclusive).

    Raises:
        ValueError: If period is CUSTOM (requires explicit dates).
    """
    today = reference or date.today()

    match period:
        case TimePeriod.TODAY:
            return DateRange(today, today)

        case TimePeriod.YESTERDAY:
            yesterday = today - timedelta(days=1)
            return DateRange(yesterday, yesterday)

        case TimePeriod.THIS_WEEK:
            # Monday = 0, Sunday = 6
            start = today - timedelta(days=today.weekday())
            return DateRange(start, today)

        case TimePeriod.LAST_WEEK:
            this_monday = today - timedelta(days=today.weekday())
            last_monday = this_monday - timedelta(weeks=1)
            last_sunday = this_monday - timedelta(days=1)
            return DateRange(last_monday, last_sunday)

        case TimePeriod.THIS_MONTH:
            start = today.replace(day=1)
            return DateRange(start, today)

        case TimePeriod.LAST_MONTH:
            first_of_this_month = today.replace(day=1)
            last_day_prev = first_of_this_month - timedelta(days=1)
            first_of_prev = last_day_prev.replace(day=1)
            return DateRange(first_of_prev, last_day_prev)

        case TimePeriod.THIS_QUARTER:
            quarter_start_month = ((today.month - 1) // 3) * 3 + 1
            start = today.replace(month=quarter_start_month, day=1)
            return DateRange(start, today)

        case TimePeriod.LAST_QUARTER:
            quarter_start_month = ((today.month - 1) // 3) * 3 + 1
            this_q_start = today.replace(month=quarter_start_month, day=1)
            last_q_end = this_q_start - timedelta(days=1)
            last_q_start_month = ((last_q_end.month - 1) // 3) * 3 + 1
            last_q_start = last_q_end.replace(month=last_q_start_month, day=1)
            return DateRange(last_q_start, last_q_end)

        case TimePeriod.THIS_YEAR:
            start = today.replace(month=1, day=1)
            return DateRange(start, today)

        case TimePeriod.LAST_YEAR:
            start = today.replace(year=today.year - 1, month=1, day=1)
            end = today.replace(year=today.year - 1, month=12, day=31)
            return DateRange(start, end)

        case TimePeriod.ROLLING_7_DAYS:
            start = today - timedelta(days=6)
            return DateRange(start, today)

        case TimePeriod.ROLLING_30_DAYS:
            start = today - timedelta(days=29)
            return DateRange(start, today)

        case TimePeriod.ROLLING_90_DAYS:
            start = today - timedelta(days=89)
            return DateRange(start, today)

        case TimePeriod.ROLLING_12_MONTHS:
            start = today.replace(year=today.year - 1)
            return DateRange(start, today)

        case TimePeriod.CUSTOM:
            raise ValueError(
                "CUSTOM period requires explicit start_date and end_date."
            )

        case _:
            raise ValueError(f"Unknown time period: {period}")


def get_previous_period(period: TimePeriod, reference: date | None = None) -> DateRange:
    """Get the equivalent previous period for comparison analysis.

    E.g., if period is THIS_MONTH (July), returns LAST_MONTH (June).
    If period is THIS_QUARTER (Q3), returns LAST_QUARTER (Q2).

    Args:
        period: The current time period.
        reference: Reference date (defaults to today).

    Returns:
        A DateRange representing the previous equivalent period.
    """
    today = reference or date.today()
    current = resolve_period(period, today)
    duration = (current.end - current.start).days + 1

    match period:
        case TimePeriod.THIS_MONTH:
            return resolve_period(TimePeriod.LAST_MONTH, today)
        case TimePeriod.THIS_QUARTER:
            return resolve_period(TimePeriod.LAST_QUARTER, today)
        case TimePeriod.THIS_YEAR:
            return resolve_period(TimePeriod.LAST_YEAR, today)
        case TimePeriod.THIS_WEEK:
            return resolve_period(TimePeriod.LAST_WEEK, today)
        case _:
            # For rolling / custom periods, shift back by duration
            prev_end = current.start - timedelta(days=1)
            prev_start = prev_end - timedelta(days=duration - 1)
            return DateRange(prev_start, prev_end)


def to_odata_date(d: date) -> str:
    """Format a date for OData V4 $filter expressions.

    Args:
        d: The date to format.

    Returns:
        ISO 8601 date string (e.g., '2026-07-01').
    """
    return d.isoformat()


def to_odata_datetime(dt: datetime) -> str:
    """Format a datetime for OData V4 $filter expressions.

    Args:
        dt: The datetime to format.

    Returns:
        ISO 8601 datetime string (e.g., '2026-07-01T00:00:00Z').
    """
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_sap_date(value: str) -> date | None:
    """Parse a SAP date string into a Python date.

    Handles common SAP date formats:
    - ISO 8601: '2026-07-01'
    - SAP OData V2 legacy: '/Date(1234567890000)/'

    Args:
        value: The date string from SAP.

    Returns:
        A date object, or None if parsing fails.
    """
    if not value:
        return None

    # ISO 8601 format
    try:
        return date.fromisoformat(value[:10])
    except (ValueError, IndexError):
        pass

    # OData V2 legacy /Date(...)/ format
    if value.startswith("/Date(") and value.endswith(")/"):
        try:
            ms = int(value[6:-2].split("+")[0].split("-")[0])
            return datetime.utcfromtimestamp(ms / 1000).date()
        except (ValueError, IndexError):
            pass

    return None


def get_period_label(period: TimePeriod) -> str:
    """Get a human-readable label for a time period.

    Args:
        period: The time period.

    Returns:
        Human-readable string (e.g., 'This Month', 'Last Quarter').
    """
    labels = {
        TimePeriod.TODAY: "Today",
        TimePeriod.YESTERDAY: "Yesterday",
        TimePeriod.THIS_WEEK: "This Week",
        TimePeriod.LAST_WEEK: "Last Week",
        TimePeriod.THIS_MONTH: "This Month",
        TimePeriod.LAST_MONTH: "Last Month",
        TimePeriod.THIS_QUARTER: "This Quarter",
        TimePeriod.LAST_QUARTER: "Last Quarter",
        TimePeriod.THIS_YEAR: "This Year",
        TimePeriod.LAST_YEAR: "Last Year",
        TimePeriod.ROLLING_7_DAYS: "Last 7 Days",
        TimePeriod.ROLLING_30_DAYS: "Last 30 Days",
        TimePeriod.ROLLING_90_DAYS: "Last 90 Days",
        TimePeriod.ROLLING_12_MONTHS: "Last 12 Months",
        TimePeriod.CUSTOM: "Custom Period",
    }
    return labels.get(period, str(period.value))
