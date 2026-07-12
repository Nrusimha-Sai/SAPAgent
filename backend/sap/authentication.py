"""
SAP authentication handler.

Supports Basic Auth for SAP S/4HANA. Extensible for OAuth 2.0
and API Key authentication in future versions.
"""

from __future__ import annotations

import httpx

from config.settings import SAPSettings


def get_auth_headers(settings: SAPSettings) -> dict[str, str]:
    """Build authentication headers for SAP requests.

    Priority:
    1. API Key (for SAP API Business Hub / sandbox)
    2. Basic Auth (username/password)

    Args:
        settings: SAP connection settings.

    Returns:
        Dict of authentication headers.
    """
    headers: dict[str, str] = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    return headers


def get_basic_auth(settings: SAPSettings) -> httpx.BasicAuth | None:
    """Get Basic Auth credentials for httpx.

    Args:
        settings: SAP connection settings.

    Returns:
        httpx.BasicAuth if credentials are configured, None otherwise.
    """
    if settings.username and settings.password:
        return httpx.BasicAuth(
            username=settings.username,
            password=settings.password,
        )
    return None
