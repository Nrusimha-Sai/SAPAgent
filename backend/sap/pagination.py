"""
SAP OData pagination handler.

Handles auto-pagination following @odata.nextLink with configurable
limits to prevent runaway queries.
"""

from __future__ import annotations

from typing import Any

from config.constants import ODATA_NEXT_LINK, ODATA_VALUE_KEY
from config.logging import get_logger

logger = get_logger(__name__)


async def paginate_results(
    fetch_fn,
    initial_url: str,
    max_pages: int = 10,
    max_records: int = 5000,
    initial_records: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Auto-paginate through OData results following nextLink.

    Args:
        fetch_fn: Async function that takes a URL and returns JSON dict.
        initial_url: The initial OData request URL (usually nextLink).
        max_pages: Maximum number of pages to fetch.
        max_records: Maximum total records to collect.
        initial_records: Records from the first page already fetched.

    Returns:
        Combined list of all entity records across pages.
    """
    all_records: list[dict[str, Any]] = initial_records or []
    current_url: str | None = initial_url
    page = 1 if initial_records else 0

    while current_url and page < max_pages:
        page += 1
        logger.debug("Fetching page", page=page, url=current_url[:200])

        response_data = await fetch_fn(current_url)
        if response_data is None:
            break

        # Extract records from response
        records = response_data.get(ODATA_VALUE_KEY, [])
        if isinstance(records, list):
            all_records.extend(records)
        elif isinstance(records, dict):
            # Single entity response
            all_records.append(records)

        # Check record limit
        if len(all_records) >= max_records:
            logger.info(
                "Max records reached, stopping pagination",
                total=len(all_records),
                max_records=max_records,
            )
            break

        # Check for next page
        current_url = response_data.get(ODATA_NEXT_LINK)
        if not current_url:
            break

    logger.info(
        "Pagination complete",
        pages=page,
        total_records=len(all_records),
    )

    return all_records
