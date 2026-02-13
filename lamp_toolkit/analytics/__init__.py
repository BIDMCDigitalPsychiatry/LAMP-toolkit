"""
Dashboard and usage analytics.

Modules:
- user_agent: Device/version parsing
- login_analysis: Login event analysis
- page_tracking: Page navigation analysis
- messaging: Message metrics
"""

from lamp_toolkit.analytics.user_agent import (
    parse_mindlamp_user_agent,
    extract_platform,
    is_mobile_device,
    is_mobile_dashboard_access,
    extract_mindlamp_version_number,
    compare_versions,
    parse_user_agents_dataframe,
)

from lamp_toolkit.analytics.login_analysis import (
    extract_login_events,
    aggregate_logins_by_device,
    aggregate_logins_by_date,
    get_most_common_device,
    calculate_login_frequency_stats,
)

from lamp_toolkit.analytics.page_tracking import (
    categorize_page_type,
    extract_page_open_events,
    aggregate_page_opens_by_type,
    aggregate_page_opens_by_date,
    calculate_time_per_page,
    get_most_viewed_pages,
    calculate_page_engagement_ratio,
)

from lamp_toolkit.analytics.messaging import (
    get_messaging_summary,
    get_message_timeline,
    analyze_messaging_patterns,
)

__all__ = [
    # user_agent
    "parse_mindlamp_user_agent",
    "extract_platform",
    "is_mobile_device",
    "is_mobile_dashboard_access",
    "extract_mindlamp_version_number",
    "compare_versions",
    "parse_user_agents_dataframe",
    # login_analysis
    "extract_login_events",
    "aggregate_logins_by_device",
    "aggregate_logins_by_date",
    "get_most_common_device",
    "calculate_login_frequency_stats",
    # page_tracking
    "categorize_page_type",
    "extract_page_open_events",
    "aggregate_page_opens_by_type",
    "aggregate_page_opens_by_date",
    "calculate_time_per_page",
    "get_most_viewed_pages",
    "calculate_page_engagement_ratio",
    # messaging
    "get_messaging_summary",
    "get_message_timeline",
    "analyze_messaging_patterns",
]
