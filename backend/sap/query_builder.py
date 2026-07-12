"""
OData Query Builder — never concatenate URLs manually.

Provides a fluent API for constructing valid OData V4 query URLs.
Isolates SAP OData syntax from the rest of the application.
"""

from __future__ import annotations

from urllib.parse import quote

from config.constants import SortDirection
from sap.models import SAPRequest


class ODataQueryBuilder:
    """Fluent builder for OData V4 query URLs.

    Usage:
        url = (
            ODataQueryBuilder(base_url, "A_SalesOrder")
            .select("SoldToParty", "TotalNetAmount")
            .filter("SalesOrderDate ge 2026-07-01")
            .order_by("TotalNetAmount", SortDirection.DESC)
            .top(10)
            .build()
        )
    """

    def __init__(self, base_url: str, entity_set: str) -> None:
        """Initialize the query builder.

        Args:
            base_url: SAP OData service base URL.
            entity_set: OData EntitySet name.
        """
        self._base_url = base_url.rstrip("/")
        self._entity_set = entity_set
        self._select: list[str] = []
        self._filters: list[str] = []
        self._order_by: list[str] = []
        self._top: int | None = None
        self._skip: int | None = None
        self._expand: list[str] = []
        self._count: bool = False

    def select(self, *fields: str) -> ODataQueryBuilder:
        """Add fields to $select.

        Args:
            fields: Field names to select.

        Returns:
            Self for chaining.
        """
        self._select.extend(fields)
        return self

    def filter(self, expression: str) -> ODataQueryBuilder:
        """Add a filter expression to $filter.

        Multiple filters are combined with 'and'.

        Args:
            expression: OData filter expression.

        Returns:
            Self for chaining.
        """
        if expression:
            self._filters.append(expression)
        return self

    def filter_eq(self, field: str, value: str) -> ODataQueryBuilder:
        """Add an equality filter.

        Args:
            field: Field name.
            value: Value to compare (string values are quoted).

        Returns:
            Self for chaining.
        """
        return self.filter(f"{field} eq '{value}'")

    def filter_ne(self, field: str, value: str) -> ODataQueryBuilder:
        """Add a not-equal filter."""
        return self.filter(f"{field} ne '{value}'")

    def filter_gt(self, field: str, value: str) -> ODataQueryBuilder:
        """Add a greater-than filter."""
        return self.filter(f"{field} gt {value}")

    def filter_ge(self, field: str, value: str) -> ODataQueryBuilder:
        """Add a greater-than-or-equal filter."""
        return self.filter(f"{field} ge {value}")

    def filter_lt(self, field: str, value: str) -> ODataQueryBuilder:
        """Add a less-than filter."""
        return self.filter(f"{field} lt {value}")

    def filter_le(self, field: str, value: str) -> ODataQueryBuilder:
        """Add a less-than-or-equal filter."""
        return self.filter(f"{field} le {value}")

    def filter_contains(self, field: str, value: str) -> ODataQueryBuilder:
        """Add a contains filter."""
        return self.filter(f"contains({field},'{value}')")

    def filter_startswith(self, field: str, value: str) -> ODataQueryBuilder:
        """Add a startswith filter."""
        return self.filter(f"startswith({field},'{value}')")

    def filter_date_range(
        self, field: str, start_date: str, end_date: str
    ) -> ODataQueryBuilder:
        """Add a date range filter.

        Args:
            field: Date field name.
            start_date: Start date (ISO format: YYYY-MM-DD).
            end_date: End date (ISO format: YYYY-MM-DD).

        Returns:
            Self for chaining.
        """
        self._filters.append(f"{field} ge {start_date}")
        self._filters.append(f"{field} le {end_date}")
        return self

    def order_by(
        self, field: str, direction: SortDirection = SortDirection.ASC
    ) -> ODataQueryBuilder:
        """Add an order-by clause.

        Args:
            field: Field to sort by.
            direction: Sort direction (ASC or DESC).

        Returns:
            Self for chaining.
        """
        self._order_by.append(f"{field} {direction.value}")
        return self

    def top(self, n: int) -> ODataQueryBuilder:
        """Set $top limit.

        Args:
            n: Maximum number of records.

        Returns:
            Self for chaining.
        """
        self._top = n
        return self

    def skip(self, n: int) -> ODataQueryBuilder:
        """Set $skip offset.

        Args:
            n: Number of records to skip.

        Returns:
            Self for chaining.
        """
        self._skip = n
        return self

    def expand(self, *navigation_properties: str) -> ODataQueryBuilder:
        """Add navigation properties to $expand.

        Args:
            navigation_properties: Navigation property names.

        Returns:
            Self for chaining.
        """
        self._expand.extend(navigation_properties)
        return self

    def count(self, include: bool = True) -> ODataQueryBuilder:
        """Include total count in response.

        Args:
            include: Whether to include count.

        Returns:
            Self for chaining.
        """
        self._count = include
        return self

    def build(self) -> str:
        """Build the complete OData URL.

        Returns:
            Valid OData V4 URL string.
        """
        url = f"{self._base_url}/{self._entity_set}"
        params: list[str] = []

        if self._select:
            params.append(f"$select={','.join(self._select)}")

        if self._filters:
            combined = " and ".join(f"({f})" for f in self._filters)
            params.append(f"$filter={combined}")

        if self._order_by:
            params.append(f"$orderby={','.join(self._order_by)}")

        if self._top is not None:
            params.append(f"$top={self._top}")

        if self._skip is not None:
            params.append(f"$skip={self._skip}")

        if self._expand:
            params.append(f"$expand={','.join(self._expand)}")

        if self._count:
            params.append("$count=true")

        if params:
            url += "?" + "&".join(params)

        return url

    def build_params(self) -> dict[str, str]:
        """Build query parameters as a dictionary (for httpx).

        Returns:
            Dict of OData query parameters.
        """
        params: dict[str, str] = {}

        if self._select:
            params["$select"] = ",".join(self._select)

        if self._filters:
            params["$filter"] = " and ".join(f"({f})" for f in self._filters)

        if self._order_by:
            params["$orderby"] = ",".join(self._order_by)

        if self._top is not None:
            params["$top"] = str(self._top)

        if self._skip is not None:
            params["$skip"] = str(self._skip)

        if self._expand:
            params["$expand"] = ",".join(self._expand)

        if self._count:
            params["$count"] = "true"

        return params

    @classmethod
    def from_sap_request(
        cls, request: SAPRequest
    ) -> ODataQueryBuilder:
        """Create a builder from a SAPRequest model.

        Args:
            request: SAPRequest model.

        Returns:
            Configured ODataQueryBuilder.
        """
        builder = cls(request.base_url, request.entity_set)
        if request.select:
            builder.select(*request.select)
        for f in request.filters:
            builder.filter(f)
        for o in request.order_by:
            parts = o.split()
            field = parts[0]
            direction = (
                SortDirection.DESC
                if len(parts) > 1 and parts[1].lower() == "desc"
                else SortDirection.ASC
            )
            builder.order_by(field, direction)
        if request.top:
            builder.top(request.top)
        if request.skip:
            builder.skip(request.skip)
        if request.expand:
            builder.expand(*request.expand)
        if request.count:
            builder.count()
        return builder
