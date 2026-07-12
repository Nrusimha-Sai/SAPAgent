"""
Core constants and enumerations for the Analytical Agentic AI platform.

Every analytical concept (field categories, operations, domains, periods)
is defined here as an enum. No module should use raw strings for these
concepts — always reference these enums.
"""

from enum import Enum, unique


@unique
class FieldCategory(str, Enum):
    """Classification category for SAP entity fields.

    Every field in the metadata registry is assigned exactly one category.
    The capability registry uses this to determine supported operations.
    """

    IDENTIFIER = "identifier"
    MEASURE = "measure"
    DIMENSION = "dimension"
    TIME_DIMENSION = "time_dimension"
    STATUS = "status"
    ATTRIBUTE = "attribute"


@unique
class AnalyticalOperation(str, Enum):
    """Supported analytical operations.

    These represent the analytical vocabulary understood by the planner.
    Each operation maps to a deterministic Python implementation in the
    analytics engine.
    """

    # Retrieval
    RETRIEVE = "retrieve"
    LOOKUP = "lookup"

    # Aggregation
    SUM = "sum"
    COUNT = "count"
    COUNT_DISTINCT = "count_distinct"
    AVG = "avg"
    MIN = "min"
    MAX = "max"
    MEDIAN = "median"
    CUMULATIVE_SUM = "cumulative_sum"
    RUNNING_TOTAL = "running_total"

    # Ranking
    TOP_N = "top_n"
    BOTTOM_N = "bottom_n"
    RANK = "rank"
    DENSE_RANK = "dense_rank"
    PERCENTILE = "percentile"

    # Grouping
    GROUP_BY = "group_by"

    # Sorting
    SORT_ASC = "sort_asc"
    SORT_DESC = "sort_desc"

    # Comparison
    COMPARE_PERIOD = "compare_period"
    COMPARE_ENTITIES = "compare_entities"

    # Trend
    TREND = "trend"
    GROWTH = "growth"
    MOVING_AVERAGE = "moving_average"

    # Contribution
    CONTRIBUTION = "contribution"
    PARETO = "pareto"
    ABC_CLASSIFICATION = "abc_classification"

    # KPI
    KPI = "kpi"

    # Root Cause
    ROOT_CAUSE = "root_cause"

    # Explainability
    EXPLAIN = "explain"

    # Forecasting (future extension)
    FORECAST = "forecast"


@unique
class Domain(str, Enum):
    """Business domains supported by the platform.

    Each domain maps to a dedicated tool (SalesTool, PurchaseTool, etc.).
    New domains can be added without changing the core architecture.
    """

    SALES = "sales"
    PURCHASE = "purchase"
    # Future extensions:
    # FINANCE = "finance"
    # INVENTORY = "inventory"
    # MATERIAL = "material"
    # PRODUCTION = "production"
    # WAREHOUSE = "warehouse"
    # HR = "hr"


@unique
class TimePeriod(str, Enum):
    """Supported relative time periods for time intelligence.

    The planner resolves these into concrete date ranges using
    utils.datetime helpers.
    """

    TODAY = "today"
    YESTERDAY = "yesterday"
    THIS_WEEK = "this_week"
    LAST_WEEK = "last_week"
    THIS_MONTH = "this_month"
    LAST_MONTH = "last_month"
    THIS_QUARTER = "this_quarter"
    LAST_QUARTER = "last_quarter"
    THIS_YEAR = "this_year"
    LAST_YEAR = "last_year"
    ROLLING_7_DAYS = "rolling_7_days"
    ROLLING_30_DAYS = "rolling_30_days"
    ROLLING_90_DAYS = "rolling_90_days"
    ROLLING_12_MONTHS = "rolling_12_months"
    CUSTOM = "custom"


@unique
class TrendGranularity(str, Enum):
    """Granularity levels for trend analysis."""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


@unique
class ComparisonType(str, Enum):
    """Types of comparison analysis."""

    MONTH_OVER_MONTH = "mom"
    QUARTER_OVER_QUARTER = "qoq"
    YEAR_OVER_YEAR = "yoy"
    ENTITY_VS_ENTITY = "entity_vs_entity"


@unique
class SortDirection(str, Enum):
    """Sort direction for ordering."""

    ASC = "asc"
    DESC = "desc"


@unique
class AggregationType(str, Enum):
    """Aggregation function types."""

    SUM = "sum"
    COUNT = "count"
    COUNT_DISTINCT = "count_distinct"
    AVG = "avg"
    MIN = "min"
    MAX = "max"
    MEDIAN = "median"


# ─── Capability Mappings ───────────────────────────────────────────────────────
# Which operations each field category supports.
# The Capability Registry uses this as the default mapping.

CATEGORY_CAPABILITIES: dict[FieldCategory, list[AnalyticalOperation]] = {
    FieldCategory.IDENTIFIER: [
        AnalyticalOperation.RETRIEVE,
        AnalyticalOperation.LOOKUP,
        AnalyticalOperation.COUNT,
        AnalyticalOperation.COUNT_DISTINCT,
    ],
    FieldCategory.MEASURE: [
        AnalyticalOperation.SUM,
        AnalyticalOperation.COUNT,
        AnalyticalOperation.AVG,
        AnalyticalOperation.MIN,
        AnalyticalOperation.MAX,
        AnalyticalOperation.MEDIAN,
        AnalyticalOperation.CUMULATIVE_SUM,
        AnalyticalOperation.RUNNING_TOTAL,
        AnalyticalOperation.TOP_N,
        AnalyticalOperation.BOTTOM_N,
        AnalyticalOperation.RANK,
        AnalyticalOperation.TREND,
        AnalyticalOperation.GROWTH,
        AnalyticalOperation.COMPARE_PERIOD,
        AnalyticalOperation.CONTRIBUTION,
        AnalyticalOperation.PARETO,
        AnalyticalOperation.ABC_CLASSIFICATION,
        AnalyticalOperation.KPI,
        AnalyticalOperation.ROOT_CAUSE,
        AnalyticalOperation.EXPLAIN,
        AnalyticalOperation.FORECAST,
    ],
    FieldCategory.DIMENSION: [
        AnalyticalOperation.GROUP_BY,
        AnalyticalOperation.RETRIEVE,
        AnalyticalOperation.COUNT_DISTINCT,
        AnalyticalOperation.TOP_N,
        AnalyticalOperation.BOTTOM_N,
        AnalyticalOperation.RANK,
        AnalyticalOperation.CONTRIBUTION,
        AnalyticalOperation.COMPARE_ENTITIES,
    ],
    FieldCategory.TIME_DIMENSION: [
        AnalyticalOperation.TREND,
        AnalyticalOperation.GROWTH,
        AnalyticalOperation.COMPARE_PERIOD,
        AnalyticalOperation.GROUP_BY,
        AnalyticalOperation.RETRIEVE,
        AnalyticalOperation.MOVING_AVERAGE,
        AnalyticalOperation.FORECAST,
    ],
    FieldCategory.STATUS: [
        AnalyticalOperation.GROUP_BY,
        AnalyticalOperation.RETRIEVE,
        AnalyticalOperation.COUNT,
        AnalyticalOperation.COUNT_DISTINCT,
    ],
    FieldCategory.ATTRIBUTE: [
        AnalyticalOperation.RETRIEVE,
        AnalyticalOperation.GROUP_BY,
    ],
}


# ─── SAP OData Constants ──────────────────────────────────────────────────────

# OData V4 system query options
ODATA_SELECT = "$select"
ODATA_FILTER = "$filter"
ODATA_ORDERBY = "$orderby"
ODATA_TOP = "$top"
ODATA_SKIP = "$skip"
ODATA_COUNT = "$count"
ODATA_EXPAND = "$expand"

# OData V4 response keys
ODATA_VALUE_KEY = "value"
ODATA_NEXT_LINK = "@odata.nextLink"
ODATA_COUNT_KEY = "@odata.count"

# SAP metadata namespace
SAP_METADATA_PATH = "$metadata"

# Default limits
DEFAULT_TOP_LIMIT = 500
MAX_TOP_LIMIT = 5000
DEFAULT_PAGE_SIZE = 1000
MAX_PAGES = 10
