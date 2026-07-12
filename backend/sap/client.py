"""
SAP OData Client — the only component that communicates with SAP.

Async HTTP client using httpx with connection pooling, retry logic,
timeouts, and pagination support. No analytics, no business logic.
"""

from __future__ import annotations

import time
from typing import Any

import httpx

from config.logging import get_logger
from config.settings import SAPSettings
from sap.authentication import get_auth_headers, get_basic_auth
from sap.models import SAPRequest, SAPResponse
from sap.normalizer import SAPNormalizer
from sap.pagination import paginate_results
from sap.query_builder import ODataQueryBuilder
from utils.exceptions import (
    SAPAuthenticationError,
    SAPConnectionError,
    SAPQueryError,
    SAPTimeoutError,
)

logger = get_logger(__name__)

# HTTP status codes that trigger retry
_RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}

# HTTP status codes that should NOT be retried
_NON_RETRYABLE_STATUS_CODES = {400, 401, 403, 404, 405}


class SAPClient:
    """Async SAP OData V4 client.

    Responsibilities:
    - Authentication
    - Connection pooling (reuse httpx.AsyncClient)
    - Retry logic (transient failures only)
    - Timeout management
    - Pagination
    - Error handling

    Must NOT perform analytics or business logic.
    """

    def __init__(self, settings: SAPSettings) -> None:
        self._settings = settings
        self._normalizer = SAPNormalizer()
        self._client: httpx.AsyncClient | None = None

    async def initialize(self) -> None:
        """Initialize the HTTP client with connection pooling."""
        auth = get_basic_auth(self._settings)
        self._client = httpx.AsyncClient(
            auth=auth,
            headers=get_auth_headers(self._settings),
            timeout=httpx.Timeout(self._settings.timeout),
            verify=self._settings.verify_ssl,
            follow_redirects=True,
            limits=httpx.Limits(
                max_connections=20,
                max_keepalive_connections=10,
            ),
        )
        logger.info(
            "SAP client initialized",
            timeout=self._settings.timeout,
        )

    async def close(self) -> None:
        """Close the HTTP client and release connections."""
        if self._client:
            await self._client.aclose()
            self._client = None
            logger.info("SAP client closed")

    def _ensure_client(self) -> httpx.AsyncClient:
        """Ensure the HTTP client is initialized."""
        if self._client is None:
            raise SAPConnectionError(
                "SAP client not initialized. Call initialize() first."
            )
        return self._client

    # ─── Metadata Discovery ────────────────────────────────────────────────

    async def fetch_metadata(self, base_url: str) -> str:
        """Fetch $metadata XML from an SAP OData service.

        Args:
            base_url: SAP service base URL.

        Returns:
            Raw $metadata XML string.

        Raises:
            SAPConnectionError: If the request fails.
        """
        client = self._ensure_client()
        url = f"{base_url.rstrip('/')}/$metadata"
        params = {}
        if self._settings.client:
            params["sap-client"] = self._settings.client

        logger.info("Fetching SAP metadata", url=url)

        try:
            response = await client.get(
                url,
                params=params,
                headers={"Accept": "application/xml"},
            )
            response.raise_for_status()
            return response.text
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (401, 403):
                raise SAPAuthenticationError(
                    f"SAP authentication failed for metadata: {e}"
                ) from e
            raise SAPConnectionError(
                f"Failed to fetch SAP metadata: {e}",
                context={"url": url, "status": e.response.status_code},
            ) from e
        except httpx.RequestError as e:
            raise SAPConnectionError(
                f"SAP connection error: {e}",
                context={"url": url},
            ) from e

    # ─── Data Queries ──────────────────────────────────────────────────────

    async def execute_query(self, request: SAPRequest) -> SAPResponse:
        """Execute an OData query against SAP.

        Args:
            request: The SAP request specification.

        Returns:
            SAPResponse with normalized data.
        """
        start = time.perf_counter()

        builder = ODataQueryBuilder.from_sap_request(request)
        url = builder.build()

        logger.info("Executing SAP query", entity=request.entity_set, url=url[:300])

        try:
            data = await self._fetch_with_retry(url)
            elapsed = time.perf_counter() - start

            return SAPResponse(
                success=True,
                data=data,
                count=len(data),
                execution_time=round(elapsed, 4),
            )

        except Exception as e:
            elapsed = time.perf_counter() - start
            logger.error(
                "SAP query failed",
                entity=request.entity_set,
                error=str(e),
                duration=elapsed,
            )
            return SAPResponse(
                success=False,
                data=[],
                errors=[str(e)],
                execution_time=round(elapsed, 4),
            )

    async def _fetch_with_retry(
        self, url: str
    ) -> list[dict[str, Any]]:
        """Fetch data with retry logic for transient failures.

        Args:
            url: OData request URL.

        Returns:
            List of entity records.
        """
        client = self._ensure_client()
        last_error: Exception | None = None
        params = {}
        if self._settings.client:
            params["sap-client"] = self._settings.client

        for attempt in range(1, self._settings.retry_count + 1):
            try:
                response = await client.get(url, params=params)

                # Non-retryable errors
                if response.status_code in _NON_RETRYABLE_STATUS_CODES:
                    if response.status_code in (401, 403):
                        raise SAPAuthenticationError(
                            f"SAP authentication failed: {response.status_code}"
                        )
                    raise SAPQueryError(
                        f"SAP query error: {response.status_code} - {response.text[:500]}",
                        context={"status": response.status_code},
                    )

                # Retryable errors
                if response.status_code in _RETRYABLE_STATUS_CODES:
                    logger.warning(
                        "Retryable SAP error",
                        status=response.status_code,
                        attempt=attempt,
                    )
                    last_error = SAPConnectionError(
                        f"SAP returned {response.status_code}"
                    )
                    if attempt < self._settings.retry_count:
                        import asyncio
                        await asyncio.sleep(
                            self._settings.retry_backoff * attempt
                        )
                        continue
                    break

                response.raise_for_status()

                # Parse JSON response
                json_data = response.json()

                # Extract records from first page
                records = json_data.get("value", [])
                if isinstance(records, dict):
                    records = [records]

                # Handle pagination if needed
                if "@odata.nextLink" in json_data:
                    next_url = json_data["@odata.nextLink"]
                    
                    async def fetch_url(u: str) -> dict[str, Any] | None:
                        r = await client.get(u, params=params)
                        r.raise_for_status()
                        return r.json()

                    records = await paginate_results(
                        fetch_url,
                        next_url,
                        max_pages=self._settings.max_pages,
                        max_records=self._settings.max_page_size * self._settings.max_pages,
                        initial_records=records,
                    )

                return records

            except httpx.TimeoutException as e:
                last_error = SAPTimeoutError(
                    f"SAP request timed out (attempt {attempt}): {e}"
                )
                logger.warning(
                    "SAP timeout", attempt=attempt, error=str(e)
                )
                if attempt < self._settings.retry_count:
                    import asyncio
                    await asyncio.sleep(
                        self._settings.retry_backoff * attempt
                    )
                    continue

            except httpx.RequestError as e:
                last_error = SAPConnectionError(
                    f"SAP connection error (attempt {attempt}): {e}"
                )
                logger.warning(
                    "SAP connection error", attempt=attempt, error=str(e)
                )
                if attempt < self._settings.retry_count:
                    import asyncio
                    await asyncio.sleep(
                        self._settings.retry_backoff * attempt
                    )
                    continue

        if last_error:
            raise last_error
        raise SAPConnectionError("SAP request failed after all retries")

    # ─── Direct JSON Fetch ─────────────────────────────────────────────────

    async def fetch_json(self, url: str) -> dict[str, Any]:
        """Fetch raw JSON from a URL (for pagination callbacks).

        Args:
            url: Full URL to fetch.

        Returns:
            Parsed JSON dict.
        """
        client = self._ensure_client()
        response = await client.get(url)
        response.raise_for_status()
        return response.json()
