"""
Google Analytics 4 — multi-tenant public version.
Uses per-user OAuth credentials via MCP OAuth 2.0 flow.
"""

import sys, os  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from mcp.server.fastmcp import FastMCP
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    BatchRunReportsRequest,
    CheckCompatibilityRequest,
    GetMetadataRequest,
    RunReportRequest,
    RunRealtimeReportRequest,
    RunPivotReportRequest,
    DateRange,
    Dimension,
    Metric,
    FilterExpression,
    FilterExpressionList,
    Filter,
    OrderBy,
    Pivot,
    CohortSpec,
    Cohort,
    CohortsRange,
    CohortReportSettings,
    MinuteRange,
)
from google.analytics.data_v1alpha import AlphaAnalyticsDataClient
from google.analytics.data_v1alpha import types as alpha_types
from google.analytics.data_v1alpha.types import (
    RunFunnelReportRequest,
    Funnel,
    FunnelStep,
    FunnelBreakdown,
    FunnelEventFilter,
    FunnelFieldFilter,
    FunnelFilterExpression,
)
from googleapiclient.discovery import build

# ═══════════════════════════════════════════════════════════════════════════════
# Config
# ═══════════════════════════════════════════════════════════════════════════════
from shared.user_creds import get_current_google_credentials
from shared.config import GOOGLE_SCOPES

mcp = FastMCP("Google Analytics 4")


def _beta() -> BetaAnalyticsDataClient:
    creds = get_current_google_credentials(GOOGLE_SCOPES["ga4"])
    return BetaAnalyticsDataClient(credentials=creds)


def _alpha() -> AlphaAnalyticsDataClient:
    creds = get_current_google_credentials(GOOGLE_SCOPES["ga4"])
    return AlphaAnalyticsDataClient(credentials=creds)


def _prop(property_id: str) -> str:
    if not property_id:
        raise ValueError(
            "property_id is required. Call list_ga4_properties first to discover the user's GA4 properties."
        )
    return f"properties/{property_id}"


def _admin():
    creds = get_current_google_credentials(GOOGLE_SCOPES["ga4"])
    return build("analyticsadmin", "v1beta", credentials=creds, cache_discovery=False)


# ═══════════════════════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════════════════════


def _rows_to_dicts(response) -> list[dict]:
    """Convert GA4 response rows into readable dicts."""
    dim_headers = [h.name for h in response.dimension_headers]
    met_headers = [h.name for h in response.metric_headers]
    rows = []
    for row in response.rows:
        d = {}
        for i, dv in enumerate(row.dimension_values):
            d[dim_headers[i]] = dv.value
        for i, mv in enumerate(row.metric_values):
            d[met_headers[i]] = mv.value
        rows.append(d)
    return rows


def _pivot_rows_to_dicts(response) -> list[dict]:
    """Convert pivot report rows into readable dicts."""
    dim_headers = [h.name for h in response.dimension_headers]
    rows = []
    for row in response.rows:
        d = {}
        for i, dv in enumerate(row.dimension_values):
            d[dim_headers[i]] = dv.value
        for pi, pivot_header in enumerate(response.pivot_headers):
            for gi, group in enumerate(pivot_header.pivot_dimension_headers):
                dim_vals = [v.value for v in group.dimension_values]
                key = "|".join(dim_vals) if dim_vals else f"pivot_{pi}_{gi}"
                met_headers = [h.name for h in response.metric_headers]
                for mi, mv in enumerate(row.metric_values):
                    idx = pi * len(met_headers) + gi * len(met_headers) + mi
                    if idx < len(row.metric_values):
                        d[f"{key}_{met_headers[mi % len(met_headers)]}"] = row.metric_values[idx].value
        rows.append(d)
    return rows


def _build_filter(filter_config: dict) -> FilterExpression:
    """Build a FilterExpression from a config dict.

    Supported formats:
        Simple string match:
            {"field": "country", "match": "United States"}
        String contains:
            {"field": "pagePath", "contains": "/blog"}
        Regex match:
            {"field": "pagePath", "regex": "^/product/.*"}
        In list:
            {"field": "eventName", "in_list": ["Signup", "Purchase"]}
        Numeric equal:
            {"field": "sessions", "numeric_eq": 5}
        Numeric greater:
            {"field": "sessions", "numeric_gt": 10}
        Numeric less:
            {"field": "sessions", "numeric_lt": 100}
        Between:
            {"field": "sessions", "between_from": 10, "between_to": 100}
        AND:
            {"and": [<filter>, <filter>, ...]}
        OR:
            {"or": [<filter>, <filter>, ...]}
        NOT:
            {"not": <filter>}
    """
    if "and" in filter_config:
        return FilterExpression(
            and_group=FilterExpressionList(
                expressions=[_build_filter(f) for f in filter_config["and"]]
            )
        )
    if "or" in filter_config:
        return FilterExpression(
            or_group=FilterExpressionList(
                expressions=[_build_filter(f) for f in filter_config["or"]]
            )
        )
    if "not" in filter_config:
        return FilterExpression(not_expression=_build_filter(filter_config["not"]))

    field = filter_config["field"]

    if "match" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                string_filter=Filter.StringFilter(
                    value=filter_config["match"],
                    match_type=Filter.StringFilter.MatchType.EXACT,
                ),
            )
        )
    if "contains" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                string_filter=Filter.StringFilter(
                    value=filter_config["contains"],
                    match_type=Filter.StringFilter.MatchType.CONTAINS,
                ),
            )
        )
    if "begins_with" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                string_filter=Filter.StringFilter(
                    value=filter_config["begins_with"],
                    match_type=Filter.StringFilter.MatchType.BEGINS_WITH,
                ),
            )
        )
    if "ends_with" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                string_filter=Filter.StringFilter(
                    value=filter_config["ends_with"],
                    match_type=Filter.StringFilter.MatchType.ENDS_WITH,
                ),
            )
        )
    if "regex" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                string_filter=Filter.StringFilter(
                    value=filter_config["regex"],
                    match_type=Filter.StringFilter.MatchType.FULL_REGEXP,
                ),
            )
        )
    if "partial_regex" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                string_filter=Filter.StringFilter(
                    value=filter_config["partial_regex"],
                    match_type=Filter.StringFilter.MatchType.PARTIAL_REGEXP,
                ),
            )
        )
    if "in_list" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                in_list_filter=Filter.InListFilter(values=filter_config["in_list"]),
            )
        )
    if "numeric_eq" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                numeric_filter=Filter.NumericFilter(
                    operation=Filter.NumericFilter.Operation.EQUAL,
                    value=Filter.NumericFilter.NumericValue(
                        double_value=float(filter_config["numeric_eq"])
                    ),
                ),
            )
        )
    if "numeric_gt" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                numeric_filter=Filter.NumericFilter(
                    operation=Filter.NumericFilter.Operation.GREATER_THAN,
                    value=Filter.NumericFilter.NumericValue(
                        double_value=float(filter_config["numeric_gt"])
                    ),
                ),
            )
        )
    if "numeric_gte" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                numeric_filter=Filter.NumericFilter(
                    operation=Filter.NumericFilter.Operation.GREATER_THAN_OR_EQUAL,
                    value=Filter.NumericFilter.NumericValue(
                        double_value=float(filter_config["numeric_gte"])
                    ),
                ),
            )
        )
    if "numeric_lt" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                numeric_filter=Filter.NumericFilter(
                    operation=Filter.NumericFilter.Operation.LESS_THAN,
                    value=Filter.NumericFilter.NumericValue(
                        double_value=float(filter_config["numeric_lt"])
                    ),
                ),
            )
        )
    if "numeric_lte" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                numeric_filter=Filter.NumericFilter(
                    operation=Filter.NumericFilter.Operation.LESS_THAN_OR_EQUAL,
                    value=Filter.NumericFilter.NumericValue(
                        double_value=float(filter_config["numeric_lte"])
                    ),
                ),
            )
        )
    if "between_from" in filter_config and "between_to" in filter_config:
        return FilterExpression(
            filter=Filter(
                field_name=field,
                between_filter=Filter.BetweenFilter(
                    from_value=Filter.NumericFilter.NumericValue(
                        double_value=float(filter_config["between_from"])
                    ),
                    to_value=Filter.NumericFilter.NumericValue(
                        double_value=float(filter_config["between_to"])
                    ),
                ),
            )
        )

    raise ValueError(f"Unknown filter type in config: {filter_config}")


# ═══════════════════════════════════════════════════════════════════════════════
# 0. DISCOVERY
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def list_ga4_properties() -> dict:
    """List all GA4 accounts and properties the authenticated user has access to.

    Call this first if you don't know the user's property_id. Returns each
    property's numeric ID (use this as `property_id` in other tools), display
    name, and the parent account.
    """
    resp = _admin().accountSummaries().list(pageSize=200).execute()
    summaries = resp.get("accountSummaries", [])
    properties = []
    for acc in summaries:
        for prop in acc.get("propertySummaries", []):
            properties.append({
                "property_id": prop["property"].split("/")[-1],
                "property_display_name": prop.get("displayName", ""),
                "property_type": prop.get("propertyType", ""),
                "account_id": acc["account"].split("/")[-1],
                "account_display_name": acc.get("displayName", ""),
            })
    return {"properties": properties, "total": len(properties)}


# ═══════════════════════════════════════════════════════════════════════════════
# 1. CORE / GENERIC TOOLS
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def run_report(
    property_id: str,
    dimensions: list[str],
    metrics: list[str],
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 100,
    offset: int = 0,
    dimension_filter: dict | None = None,
    metric_filter: dict | None = None,
    order_by_metric: str | None = None,
    order_by_dimension: str | None = None,
    order_descending: bool = True,
    keep_empty_rows: bool = False,
) -> dict:
    """Run a custom GA4 report with any dimensions, metrics, and filters.

    Args:
        dimensions: GA4 dimension names (e.g. ["date", "pagePath", "sessionSource"]).
            Max 9 per request.
        metrics: GA4 metric names (e.g. ["sessions", "totalUsers", "bounceRate"]).
            Max 10 per request.
        start_date: YYYY-MM-DD or relative ("7daysAgo", "30daysAgo", "yesterday", "today")
        end_date: YYYY-MM-DD or relative
        limit: Max rows (default 100, max 250000)
        offset: Row offset for pagination (default 0)
        dimension_filter: Advanced filter dict. Supports:
            Simple: {"field": "country", "match": "United States"}
            Contains: {"field": "pagePath", "contains": "/blog"}
            Regex: {"field": "pagePath", "regex": "^/product/.*"}
            In list: {"field": "eventName", "in_list": ["Signup", "Purchase"]}
            Numeric: {"field": "sessions", "numeric_gt": 10}
            Between: {"field": "sessions", "between_from": 10, "between_to": 100}
            AND/OR/NOT: {"and": [filter1, filter2]}, {"or": [...]}, {"not": filter}
        metric_filter: Same syntax as dimension_filter but for metrics
        order_by_metric: Metric name to sort by
        order_by_dimension: Dimension name to sort by
        order_descending: Sort direction (default True = descending)
        keep_empty_rows: Include rows with all zero metrics (default False)
    """
    request_kwargs = dict(
        property=_prop(property_id),
        date_ranges=[DateRange(start_date=start_date, end_date=end_date)],
        dimensions=[Dimension(name=d) for d in dimensions],
        metrics=[Metric(name=m) for m in metrics],
        limit=limit,
        offset=offset,
        keep_empty_rows=keep_empty_rows,
    )

    if dimension_filter:
        request_kwargs["dimension_filter"] = _build_filter(dimension_filter)
    if metric_filter:
        request_kwargs["metric_filter"] = _build_filter(metric_filter)

    order_bys = []
    if order_by_metric:
        order_bys.append(
            OrderBy(
                metric=OrderBy.MetricOrderBy(metric_name=order_by_metric),
                desc=order_descending,
            )
        )
    if order_by_dimension:
        order_bys.append(
            OrderBy(
                dimension=OrderBy.DimensionOrderBy(dimension_name=order_by_dimension),
                desc=order_descending,
            )
        )
    if order_bys:
        request_kwargs["order_bys"] = order_bys

    response = _beta().run_report(RunReportRequest(**request_kwargs))
    rows = _rows_to_dicts(response)
    return {
        "rows": rows,
        "row_count": response.row_count,
        "metadata": {
            "currency_code": response.metadata.currency_code if response.metadata else None,
            "time_zone": response.metadata.time_zone if response.metadata else None,
        },
    }


@mcp.tool()
def run_report_comparison(
    property_id: str,
    dimensions: list[str],
    metrics: list[str],
    period1_start: str = "14daysAgo",
    period1_end: str = "8daysAgo",
    period2_start: str = "7daysAgo",
    period2_end: str = "yesterday",
    limit: int = 100,
    dimension_filter: dict | None = None,
    order_by_metric: str | None = None,
    order_descending: bool = True,
) -> dict:
    """Compare two date ranges side by side (e.g. this week vs last week).

    Args:
        dimensions: GA4 dimension names
        metrics: GA4 metric names
        period1_start: First period start date
        period1_end: First period end date
        period2_start: Second period start date
        period2_end: Second period end date
        limit: Max rows, one per dimension key with both periods (default 100)
        dimension_filter: Advanced filter dict (see run_report for syntax)
        order_by_metric: Metric to sort by
        order_descending: Sort direction

    Returns: rows with period1_<metric> and period2_<metric> ("0" when the
        key has no data in that period); row_count (GA4's count, one per key
        per period); returned_rows.
    """
    request_kwargs = dict(
        property=_prop(property_id),
        date_ranges=[
            DateRange(start_date=period1_start, end_date=period1_end, name="period1"),
            DateRange(start_date=period2_start, end_date=period2_end, name="period2"),
        ],
        dimensions=[Dimension(name=d) for d in dimensions],
        metrics=[Metric(name=m) for m in metrics],
        # GA4 returns one row per key per period, so fetch both periods' rows
        limit=min(limit * 2, 250000),
    )

    if dimension_filter:
        request_kwargs["dimension_filter"] = _build_filter(dimension_filter)
    if order_by_metric:
        request_kwargs["order_bys"] = [
            OrderBy(
                metric=OrderBy.MetricOrderBy(metric_name=order_by_metric),
                desc=order_descending,
            )
        ]

    response = _beta().run_report(RunReportRequest(**request_kwargs))

    dim_headers = [h.name for h in response.dimension_headers]
    met_headers = [h.name for h in response.metric_headers]
    # With two date ranges GA4 adds a "dateRange" dimension and returns one
    # row per key per period, valued by the names above (date_range_N when
    # unnamed). Join them into one row per key. Labelling every row period1_
    # here used to hide the second period.
    dr = dim_headers.index("dateRange") if "dateRange" in dim_headers else None
    periods = {"period1": "period1", "period2": "period2",
               "date_range_0": "period1", "date_range_1": "period2"}
    merged: dict[tuple, dict] = {}
    for row in response.rows:
        values = [dv.value for dv in row.dimension_values]
        key = tuple(v for i, v in enumerate(values) if i != dr)
        d = merged.get(key)
        if d is None:
            d = {h: v for i, (h, v) in enumerate(zip(dim_headers, values)) if i != dr}
            for p in ("period1", "period2"):
                for m in met_headers:
                    d[f"{p}_{m}"] = "0"
            merged[key] = d
        if dr is None:
            # Both periods' metrics in one row, one after the other
            for i, mv in enumerate(row.metric_values):
                p = "period1" if i < len(met_headers) else "period2"
                d[f"{p}_{met_headers[i % len(met_headers)]}"] = mv.value
        else:
            p = periods.get(values[dr], values[dr])
            for i, m in enumerate(met_headers):
                d[f"{p}_{m}"] = row.metric_values[i].value
    rows = list(merged.values())[:limit]

    return {
        "rows": rows,
        "row_count": response.row_count,
        "returned_rows": len(rows),
        "period1": f"{period1_start} to {period1_end}",
        "period2": f"{period2_start} to {period2_end}",
    }


@mcp.tool()
def run_pivot_report(
    property_id: str,
    dimensions: list[str],
    metrics: list[str],
    pivot_dimensions: list[str],
    pivot_limit: int = 10,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    dimension_filter: dict | None = None,
) -> dict:
    """Run a pivot report — cross-tabulate dimensions like a pivot table.

    Example: rows=source, columns=deviceCategory, values=sessions
    This shows sessions for each source broken down by device type.

    Args:
        dimensions: Row dimensions (e.g. ["sessionSource"])
        metrics: Metric values (e.g. ["sessions", "conversions"])
        pivot_dimensions: Column dimensions to pivot on (e.g. ["deviceCategory"])
        pivot_limit: Max pivot columns (default 10)
        start_date: Start date
        end_date: End date
        dimension_filter: Advanced filter dict (see run_report for syntax)
    """
    request_kwargs = dict(
        property=_prop(property_id),
        date_ranges=[DateRange(start_date=start_date, end_date=end_date)],
        dimensions=[Dimension(name=d) for d in dimensions + pivot_dimensions],
        metrics=[Metric(name=m) for m in metrics],
        pivots=[
            Pivot(
                field_names=dimensions,
                limit=250,
            ),
            Pivot(
                field_names=pivot_dimensions,
                limit=pivot_limit,
            ),
        ],
    )

    if dimension_filter:
        request_kwargs["dimension_filter"] = _build_filter(dimension_filter)

    response = _beta().run_pivot_report(RunPivotReportRequest(**request_kwargs))
    return {
        "rows": _pivot_rows_to_dicts(response),
        "row_count": response.row_count,
    }


@mcp.tool()
def run_cohort_report(
    property_id: str,
    cohort_dimension: str = "firstSessionDate",
    metrics: list[str] | None = None,
    granularity: str = "WEEKLY",
    start_date: str = "2024-01-01",
    end_date: str = "yesterday",
    cohort_count: int = 4,
) -> dict:
    """Run a cohort analysis — track user groups over time.

    Shows how users acquired in a specific period behave in subsequent periods.

    Args:
        cohort_dimension: Dimension defining the cohort ("firstSessionDate")
        metrics: Metrics to track (default: ["activeUsers", "cohortActiveUsers"])
        granularity: "DAILY", "WEEKLY", or "MONTHLY"
        start_date: Cohort start date (YYYY-MM-DD)
        end_date: Cohort end date (YYYY-MM-DD)
        cohort_count: Number of cohort periods to track (default 4)
    """
    if metrics is None:
        metrics = ["activeUsers", "cohortActiveUsers", "cohortTotalUsers"]

    granularity_map = {
        "DAILY": CohortsRange.Granularity.DAILY,
        "WEEKLY": CohortsRange.Granularity.WEEKLY,
        "MONTHLY": CohortsRange.Granularity.MONTHLY,
    }

    request = RunReportRequest(
        property=_prop(property_id),
        dimensions=[
            Dimension(name="cohort"),
            Dimension(name="cohortNthDay" if granularity == "DAILY" else
                      "cohortNthWeek" if granularity == "WEEKLY" else "cohortNthMonth"),
        ],
        metrics=[Metric(name=m) for m in metrics],
        cohort_spec=CohortSpec(
            cohorts=[
                Cohort(
                    name="cohort",
                    dimension=cohort_dimension,
                    date_range=DateRange(start_date=start_date, end_date=end_date),
                )
            ],
            cohorts_range=CohortsRange(
                granularity=granularity_map.get(granularity, CohortsRange.Granularity.WEEKLY),
                start_offset=0,
                end_offset=cohort_count,
            ),
            cohort_report_settings=CohortReportSettings(accumulate=False),
        ),
    )

    response = _beta().run_report(request)
    return {
        "rows": _rows_to_dicts(response),
        "row_count": response.row_count,
        "granularity": granularity,
    }


@mcp.tool()
def run_funnel_report(
    property_id: str,
    steps: list[dict],
    breakdown_dimension: str | None = None,
    start_date: str = "30daysAgo",
    end_date: str = "yesterday",
) -> dict:
    """Run a funnel analysis — track user progression through defined steps.

    Args:
        steps: List of funnel steps, each with "name" and "event" keys.
            Example: [
                {"name": "Visit", "event": "session_start"},
                {"name": "Signup", "event": "Signup"},
                {"name": "Purchase", "event": "Successful Payment"}
            ]
        breakdown_dimension: Optional dimension to break down funnel by
            (e.g. "deviceCategory", "country")
        start_date: Start date
        end_date: End date
    """
    funnel_steps = []
    for step in steps:
        funnel_steps.append(
            FunnelStep(
                name=step["name"],
                filter_expression=FunnelFilterExpression(
                    funnel_event_filter=FunnelEventFilter(
                        event_name=step["event"],
                    )
                ),
            )
        )

    request_kwargs = dict(
        property=_prop(property_id),
        date_ranges=[alpha_types.DateRange(start_date=start_date, end_date=end_date)],
        funnel=Funnel(steps=funnel_steps),
    )

    if breakdown_dimension:
        request_kwargs["funnel_breakdown"] = FunnelBreakdown(
            breakdown_dimension=alpha_types.Dimension(name=breakdown_dimension),
        )

    response = _alpha().run_funnel_report(RunFunnelReportRequest(**request_kwargs))

    results = {}
    if response.funnel_table:
        sub = response.funnel_table
        dim_headers = [h.name for h in sub.dimension_headers]
        met_headers = [h.name for h in sub.metric_headers]
        rows = []
        for row in sub.rows:
            d = {}
            for i, dv in enumerate(row.dimension_values):
                d[dim_headers[i]] = dv.value
            for i, mv in enumerate(row.metric_values):
                d[met_headers[i]] = mv.value
            rows.append(d)
        results["funnel_table"] = rows

    return results


@mcp.tool()
def batch_reports(
    property_id: str,
    reports: list[dict],
) -> list[dict]:
    """Run multiple reports in a single API call (up to 5 reports).

    More efficient than calling run_report multiple times.

    Args:
        reports: List of report configs, each with keys:
            - dimensions: list[str]
            - metrics: list[str]
            - start_date: str (default "7daysAgo")
            - end_date: str (default "yesterday")
            - limit: int (default 100)
            - dimension_filter: dict (optional, see run_report for syntax)
    """
    requests = []
    for r in reports[:5]:
        kwargs = dict(
            property=_prop(property_id),
            date_ranges=[
                DateRange(
                    start_date=r.get("start_date", "7daysAgo"),
                    end_date=r.get("end_date", "yesterday"),
                )
            ],
            dimensions=[Dimension(name=d) for d in r["dimensions"]],
            metrics=[Metric(name=m) for m in r["metrics"]],
            limit=r.get("limit", 100),
        )
        if r.get("dimension_filter"):
            kwargs["dimension_filter"] = _build_filter(r["dimension_filter"])
        requests.append(RunReportRequest(**kwargs))

    response = _beta().batch_run_reports(
        BatchRunReportsRequest(property=_prop(property_id), requests=requests)
    )

    results = []
    for report in response.reports:
        results.append({
            "rows": _rows_to_dicts(report),
            "row_count": report.row_count,
        })
    return results


@mcp.tool()
def get_metadata(property_id: str) -> dict:
    """Get all available GA4 dimensions and metrics for this property.

    Returns the full list of dimensions and metrics you can use in reports,
    including custom definitions.
    """
    response = _beta().get_metadata(GetMetadataRequest(name=f"{_prop(property_id)}/metadata"))

    dimensions = []
    for d in response.dimensions:
        dimensions.append({
            "api_name": d.api_name,
            "display_name": d.ui_name,
            "description": d.description,
            "category": d.category,
            "custom": d.custom_definition,
        })

    metrics = []
    for m in response.metrics:
        metrics.append({
            "api_name": m.api_name,
            "display_name": m.ui_name,
            "description": m.description,
            "category": m.category,
            "type": m.type_.name if m.type_ else None,
            "custom": m.custom_definition,
        })

    return {
        "dimensions_count": len(dimensions),
        "metrics_count": len(metrics),
        "dimensions": dimensions,
        "metrics": metrics,
    }


@mcp.tool()
def check_compatibility(
    property_id: str,
    dimensions: list[str],
    metrics: list[str],
) -> dict:
    """Check if specific dimensions and metrics are compatible with each other.

    Use this before running a report to verify your dimension/metric combination works.

    Args:
        dimensions: Dimension names to check
        metrics: Metric names to check
    """
    response = _beta().check_compatibility(
        CheckCompatibilityRequest(
            property=_prop(property_id),
            dimensions=[Dimension(name=d) for d in dimensions],
            metrics=[Metric(name=m) for m in metrics],
        )
    )

    dim_compat = []
    for dc in response.dimension_compatibilities:
        dim_compat.append({
            "name": dc.dimension_metadata.api_name,
            "compatible": dc.compatibility.name,
        })

    met_compat = []
    for mc in response.metric_compatibilities:
        met_compat.append({
            "name": mc.metric_metadata.api_name,
            "compatible": mc.compatibility.name,
        })

    return {
        "dimension_compatibilities": dim_compat,
        "metric_compatibilities": met_compat,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# 2. TRAFFIC & ACQUISITION
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_traffic_overview(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get daily traffic overview: sessions, users, pageviews, bounce rate, duration, engagement.

    Args:
        start_date: Start date (YYYY-MM-DD or "7daysAgo", "30daysAgo")
        end_date: End date (YYYY-MM-DD or "yesterday", "today")
    """
    result = run_report(
        property_id=property_id,
        dimensions=["date"],
        metrics=[
            "sessions",
            "totalUsers",
            "newUsers",
            "screenPageViews",
            "bounceRate",
            "averageSessionDuration",
            "engagementRate",
            "engagedSessions",
            "sessionsPerUser",
            "screenPageViewsPerSession",
        ],
        start_date=start_date,
        end_date=end_date,
        order_by_dimension="date",
        order_descending=False,
    )
    return result["rows"]


@mcp.tool()
def get_traffic_sources(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get traffic breakdown by source/medium.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows (default 20)
    """
    result = run_report(
        property_id=property_id,
        dimensions=["sessionSource", "sessionMedium"],
        metrics=[
            "sessions",
            "totalUsers",
            "newUsers",
            "bounceRate",
            "averageSessionDuration",
            "conversions",
            "engagementRate",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="sessions",
    )
    return result["rows"]


@mcp.tool()
def get_user_acquisition(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get first user acquisition channels — how users were FIRST acquired.

    Different from traffic sources which show session-level source.
    This shows the original channel that first brought each user.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows (default 20)
    """
    result = run_report(
        property_id=property_id,
        dimensions=["firstUserSource", "firstUserMedium", "firstUserCampaignName"],
        metrics=[
            "totalUsers",
            "newUsers",
            "engagedSessions",
            "engagementRate",
            "conversions",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="totalUsers",
    )
    return result["rows"]


@mcp.tool()
def get_channel_grouping(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get traffic by default channel grouping (Organic Search, Paid Search, Direct, etc.).

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["sessionDefaultChannelGroup"],
        metrics=[
            "sessions",
            "totalUsers",
            "newUsers",
            "bounceRate",
            "averageSessionDuration",
            "conversions",
            "engagementRate",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="sessions",
    )
    return result["rows"]


@mcp.tool()
def get_campaign_performance(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get campaign performance: sessions, users, conversions per campaign.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows (default 20)
    """
    result = run_report(
        property_id=property_id,
        dimensions=["sessionCampaignName", "sessionSource", "sessionMedium"],
        metrics=[
            "sessions",
            "totalUsers",
            "bounceRate",
            "averageSessionDuration",
            "conversions",
            "engagementRate",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="sessions",
    )
    return result["rows"]


@mcp.tool()
def get_google_ads_performance(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get Google Ads performance in GA4: ad group, keyword, campaign with engagement metrics.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=[
            "sessionGoogleAdsAdGroupName",
            "sessionGoogleAdsQuery",
            "sessionCampaignName",
        ],
        metrics=[
            "sessions",
            "totalUsers",
            "bounceRate",
            "conversions",
            "engagementRate",
            "averageSessionDuration",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="sessions",
    )
    return result["rows"]


# ═══════════════════════════════════════════════════════════════════════════════
# 3. CONTENT & PAGES
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_top_pages(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get top pages by pageviews with engagement metrics.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows (default 20)
    """
    result = run_report(
        property_id=property_id,
        dimensions=["pagePath", "pageTitle"],
        metrics=[
            "screenPageViews",
            "totalUsers",
            "bounceRate",
            "averageSessionDuration",
            "engagementRate",
            "screenPageViewsPerSession",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="screenPageViews",
    )
    return result["rows"]


@mcp.tool()
def get_landing_pages(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get landing page performance: which pages users enter the site from.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows (default 20)
    """
    result = run_report(
        property_id=property_id,
        dimensions=["landingPage"],
        metrics=[
            "sessions",
            "totalUsers",
            "newUsers",
            "bounceRate",
            "averageSessionDuration",
            "conversions",
            "engagementRate",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="sessions",
    )
    return result["rows"]


@mcp.tool()
def get_page_performance(
    property_id: str,
    page_path: str,
    start_date: str = "30daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get detailed daily performance for a specific page.

    Args:
        page_path: The page path to analyze (e.g. "/virtual-staging", "/pricing")
        start_date: Start date
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["date"],
        metrics=[
            "screenPageViews",
            "totalUsers",
            "newUsers",
            "bounceRate",
            "averageSessionDuration",
            "conversions",
            "engagementRate",
        ],
        start_date=start_date,
        end_date=end_date,
        dimension_filter={"field": "pagePath", "contains": page_path},
        order_by_dimension="date",
        order_descending=False,
    )
    return result["rows"]


@mcp.tool()
def get_exit_pages(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get pages where users most frequently exit the site.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["pagePath"],
        metrics=[
            "sessions",
            "totalUsers",
            "bounceRate",
            "userEngagementDuration",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="bounceRate",
        order_descending=True,
    )
    return result["rows"]


# ═══════════════════════════════════════════════════════════════════════════════
# 4. USERS & DEMOGRAPHICS
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_user_demographics(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get user demographics: country breakdown with engagement metrics.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows (default 20)
    """
    result = run_report(
        property_id=property_id,
        dimensions=["country"],
        metrics=[
            "totalUsers",
            "newUsers",
            "sessions",
            "engagementRate",
            "conversions",
            "averageSessionDuration",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="totalUsers",
    )
    return result["rows"]


@mcp.tool()
def get_user_cities(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    country: str | None = None,
    limit: int = 20,
) -> list[dict]:
    """Get user locations by city.

    Args:
        start_date: Start date
        end_date: End date
        country: Optional country filter (e.g. "United States")
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["city", "country"],
        metrics=["totalUsers", "sessions", "engagementRate"],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        dimension_filter={"field": "country", "match": country} if country else None,
        order_by_metric="totalUsers",
    )
    return result["rows"]


@mcp.tool()
def get_user_language(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get user language preferences.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["language"],
        metrics=["totalUsers", "sessions", "engagementRate", "conversions"],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="totalUsers",
    )
    return result["rows"]


@mcp.tool()
def get_user_age_gender(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get user age and gender breakdown (requires Google Signals enabled).

    Args:
        start_date: Start date
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["userAgeBracket", "userGender"],
        metrics=["totalUsers", "sessions", "engagementRate", "conversions"],
        start_date=start_date,
        end_date=end_date,
        order_by_metric="totalUsers",
    )
    return result["rows"]


@mcp.tool()
def get_new_vs_returning(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get new vs returning users comparison.

    Args:
        start_date: Start date
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["newVsReturning"],
        metrics=[
            "totalUsers",
            "sessions",
            "bounceRate",
            "averageSessionDuration",
            "conversions",
            "engagementRate",
            "screenPageViewsPerSession",
        ],
        start_date=start_date,
        end_date=end_date,
    )
    return result["rows"]


# ═══════════════════════════════════════════════════════════════════════════════
# 5. TECHNOLOGY & DEVICES
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_device_breakdown(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get device category (desktop/mobile/tablet) breakdown.

    Args:
        start_date: Start date
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["deviceCategory"],
        metrics=[
            "sessions",
            "totalUsers",
            "bounceRate",
            "averageSessionDuration",
            "conversions",
            "engagementRate",
        ],
        start_date=start_date,
        end_date=end_date,
    )
    return result["rows"]


@mcp.tool()
def get_browser_breakdown(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 15,
) -> list[dict]:
    """Get browser usage breakdown (Chrome, Safari, Firefox, etc.).

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["browser"],
        metrics=[
            "sessions",
            "totalUsers",
            "bounceRate",
            "averageSessionDuration",
            "engagementRate",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="sessions",
    )
    return result["rows"]


@mcp.tool()
def get_os_breakdown(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 15,
) -> list[dict]:
    """Get operating system breakdown (Windows, macOS, Android, iOS, etc.).

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["operatingSystem"],
        metrics=[
            "sessions",
            "totalUsers",
            "bounceRate",
            "conversions",
            "engagementRate",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="sessions",
    )
    return result["rows"]


@mcp.tool()
def get_screen_resolution(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 15,
) -> list[dict]:
    """Get screen resolution breakdown — useful for responsive design decisions.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["screenResolution", "deviceCategory"],
        metrics=["totalUsers", "sessions", "engagementRate"],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="totalUsers",
    )
    return result["rows"]


# ═══════════════════════════════════════════════════════════════════════════════
# 6. EVENTS & CONVERSIONS
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_conversions(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get conversion events by date.

    Args:
        start_date: Start date
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["date", "eventName"],
        metrics=["eventCount", "totalUsers", "eventValue"],
        start_date=start_date,
        end_date=end_date,
        order_by_dimension="date",
        order_descending=False,
    )
    return result["rows"]


@mcp.tool()
def get_all_events(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 50,
) -> list[dict]:
    """Get all events with counts — full event inventory for the property.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows (default 50)
    """
    result = run_report(
        property_id=property_id,
        dimensions=["eventName"],
        metrics=[
            "eventCount",
            "totalUsers",
            "eventCountPerUser",
            "eventValue",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="eventCount",
    )
    return result["rows"]


@mcp.tool()
def get_event_by_page(
    property_id: str,
    event_name: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get a specific event broken down by page path.

    Args:
        event_name: The event name (e.g. "Signup", "purchase", "click")
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["pagePath"],
        metrics=["eventCount", "totalUsers"],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        dimension_filter={"field": "eventName", "match": event_name},
        order_by_metric="eventCount",
    )
    return result["rows"]


@mcp.tool()
def get_event_by_source(
    property_id: str,
    event_name: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get a specific event broken down by traffic source.

    Args:
        event_name: The event name
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["sessionSource", "sessionMedium"],
        metrics=["eventCount", "totalUsers", "conversions"],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        dimension_filter={"field": "eventName", "match": event_name},
        order_by_metric="eventCount",
    )
    return result["rows"]


@mcp.tool()
def get_ecommerce_overview(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get e-commerce overview: revenue, transactions, average purchase value by date.

    Args:
        start_date: Start date
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["date"],
        metrics=[
            "ecommercePurchases",
            "purchaseRevenue",
            "totalPurchasers",
            "averagePurchaseRevenue",
            "averagePurchaseRevenuePerUser",
            "transactions",
            "transactionsPerPurchaser",
        ],
        start_date=start_date,
        end_date=end_date,
        order_by_dimension="date",
        order_descending=False,
    )
    return result["rows"]


@mcp.tool()
def get_ecommerce_by_source(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
    limit: int = 20,
) -> list[dict]:
    """Get e-commerce performance by traffic source — which sources generate revenue.

    Args:
        start_date: Start date
        end_date: End date
        limit: Max rows
    """
    result = run_report(
        property_id=property_id,
        dimensions=["sessionSource", "sessionMedium"],
        metrics=[
            "ecommercePurchases",
            "purchaseRevenue",
            "totalPurchasers",
            "averagePurchaseRevenue",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="purchaseRevenue",
    )
    return result["rows"]


# ═══════════════════════════════════════════════════════════════════════════════
# 7. ENGAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_engagement_overview(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get engagement overview by date: engagement rate, duration, events per session.

    Args:
        start_date: Start date
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["date"],
        metrics=[
            "engagementRate",
            "engagedSessions",
            "averageSessionDuration",
            "userEngagementDuration",
            "eventCount",
            "eventsPerSession",
            "screenPageViewsPerSession",
            "sessionsPerUser",
        ],
        start_date=start_date,
        end_date=end_date,
        order_by_dimension="date",
        order_descending=False,
    )
    return result["rows"]


@mcp.tool()
def get_hourly_traffic(
    property_id: str,
    start_date: str = "7daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get traffic broken down by hour of day — find peak usage times.

    Args:
        start_date: Start date
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["hour"],
        metrics=[
            "sessions",
            "totalUsers",
            "engagementRate",
            "conversions",
        ],
        start_date=start_date,
        end_date=end_date,
        order_by_dimension="hour",
        order_descending=False,
    )
    return result["rows"]


@mcp.tool()
def get_day_of_week_traffic(
    property_id: str,
    start_date: str = "30daysAgo",
    end_date: str = "yesterday",
) -> list[dict]:
    """Get traffic broken down by day of week — find best days.

    Args:
        start_date: Start date (use 30+ days for meaningful data)
        end_date: End date
    """
    result = run_report(
        property_id=property_id,
        dimensions=["dayOfWeek"],
        metrics=[
            "sessions",
            "totalUsers",
            "engagementRate",
            "conversions",
            "bounceRate",
        ],
        start_date=start_date,
        end_date=end_date,
        order_by_dimension="dayOfWeek",
        order_descending=False,
    )
    return result["rows"]


# ═══════════════════════════════════════════════════════════════════════════════
# 8. REAL-TIME
# ═══════════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_realtime_users(property_id: str) -> dict:
    """Get current real-time active users on the site."""
    request = RunRealtimeReportRequest(
        property=_prop(property_id),
        metrics=[Metric(name="activeUsers")],
    )
    response = _beta().run_realtime_report(request)
    active = 0
    if response.rows:
        active = int(response.rows[0].metric_values[0].value)
    return {"active_users": active}


@mcp.tool()
def get_realtime_by_page(property_id: str) -> list[dict]:
    """Get real-time active users broken down by page."""
    request = RunRealtimeReportRequest(
        property=_prop(property_id),
        dimensions=[Dimension(name="unifiedScreenName")],
        metrics=[Metric(name="activeUsers")],
    )
    response = _beta().run_realtime_report(request)
    return _rows_to_dicts(response)


@mcp.tool()
def get_realtime_by_source(property_id: str) -> list[dict]:
    """Get real-time active users broken down by traffic source."""
    request = RunRealtimeReportRequest(
        property=_prop(property_id),
        dimensions=[Dimension(name="source")],
        metrics=[Metric(name="activeUsers")],
    )
    response = _beta().run_realtime_report(request)
    return _rows_to_dicts(response)


@mcp.tool()
def get_realtime_by_country(property_id: str) -> list[dict]:
    """Get real-time active users broken down by country."""
    request = RunRealtimeReportRequest(
        property=_prop(property_id),
        dimensions=[Dimension(name="country")],
        metrics=[Metric(name="activeUsers")],
    )
    response = _beta().run_realtime_report(request)
    return _rows_to_dicts(response)


@mcp.tool()
def get_realtime_by_device(property_id: str) -> list[dict]:
    """Get real-time active users broken down by device category."""
    request = RunRealtimeReportRequest(
        property=_prop(property_id),
        dimensions=[Dimension(name="deviceCategory")],
        metrics=[Metric(name="activeUsers")],
    )
    response = _beta().run_realtime_report(request)
    return _rows_to_dicts(response)


@mcp.tool()
def get_realtime_events(property_id: str) -> list[dict]:
    """Get real-time events happening right now."""
    request = RunRealtimeReportRequest(
        property=_prop(property_id),
        dimensions=[Dimension(name="eventName")],
        metrics=[Metric(name="eventCount")],
    )
    response = _beta().run_realtime_report(request)
    return _rows_to_dicts(response)


@mcp.tool()
def get_realtime_last_minutes(
    property_id: str,
    minutes: int = 30,
) -> list[dict]:
    """Get active users for each minute in the last N minutes.

    Args:
        minutes: Number of minutes to look back (max 60, default 30)
    """
    minutes = min(minutes, 60)
    request = RunRealtimeReportRequest(
        property=_prop(property_id),
        minute_ranges=[MinuteRange(start_minutes_ago=minutes, end_minutes_ago=0)],
        dimensions=[Dimension(name="minutesAgo")],
        metrics=[Metric(name="activeUsers")],
    )
    response = _beta().run_realtime_report(request)
    return _rows_to_dicts(response)


# ═══════════════════════════════════════════════════════════════════════════════
# Entry point
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    mcp.run()
