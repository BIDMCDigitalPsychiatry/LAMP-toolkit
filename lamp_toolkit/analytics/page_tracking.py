"""
Page open event tracking from lamp.analytics.

Extracts and analyzes page navigation events to understand how participants
use different sections of the mindLAMP app.
"""

import pandas as pd
from typing import List, Optional


def categorize_page_type(page_name: str) -> str:
    """
    Categorize page into type (portal, learn, manage, assess, etc.).

    Parameters
    ----------
    page_name : str
        Page name from analytics event

    Returns
    -------
    str
        Page type category
    """
    page_lower = str(page_name).lower()

    if "portal" in page_lower or page_lower == "home":
        return "portal"
    elif "learn" in page_lower:
        return "learn"
    elif "manage" in page_lower:
        return "manage"
    elif "assess" in page_lower or "survey" in page_lower:
        return "assess"
    elif "prevent" in page_lower:
        return "prevent"
    elif "feed" in page_lower:
        return "feed"
    elif "settings" in page_lower or "profile" in page_lower:
        return "settings"
    else:
        return "other"


def extract_page_open_events(
    analytics_data: pd.DataFrame, start_time: Optional[int] = None, end_time: Optional[int] = None
) -> pd.DataFrame:
    """
    Extract page open events from lamp.analytics data.

    Parameters
    ----------
    analytics_data : pd.DataFrame
        Analytics sensor data
    start_time : int or None, optional
        Start time (epoch ms)
    end_time : int or None, optional
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        DataFrame with columns:
        - timestamp
        - page_type
        - page_name
        - duration_ms (time spent on page)
    """
    if analytics_data.empty:
        return pd.DataFrame()

    df = analytics_data.copy()

    # Filter for page open events
    if "type" in df.columns:
        df = df[df["type"] == "open_page"]
    elif "data" in df.columns:
        df = df[
            df.apply(
                lambda row: (
                    row.get("data", {}).get("type") == "open_page"
                    if isinstance(row.get("data"), dict)
                    else False
                ),
                axis=1,
            )
        ]

    if df.empty:
        return pd.DataFrame()

    # Filter by time range
    if start_time and "timestamp" in df.columns:
        df = df[df["timestamp"] >= start_time]
    if end_time and "timestamp" in df.columns:
        df = df[df["timestamp"] <= end_time]

    if df.empty:
        return pd.DataFrame()

    # Extract page info
    result_data = []
    for _, row in df.iterrows():
        page_name = row.get(
            "page",
            (
                row.get("data", {}).get("page", "Unknown")
                if isinstance(row.get("data"), dict)
                else "Unknown"
            ),
        )
        duration = row.get(
            "duration",
            row.get("data", {}).get("duration") if isinstance(row.get("data"), dict) else None,
        )

        result_data.append(
            {
                "timestamp": row.get("timestamp"),
                "page_name": page_name,
                "page_type": categorize_page_type(page_name),
                "duration_ms": duration,
            }
        )

    return pd.DataFrame(result_data)


def aggregate_page_opens_by_type(page_events_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate page opens into counts by type.

    Parameters
    ----------
    page_events_df : pd.DataFrame
        DataFrame from extract_page_open_events()

    Returns
    -------
    pd.DataFrame
        Summary with columns for each page type count and total
    """
    if page_events_df.empty:
        return pd.DataFrame()

    # Count by page type
    counts = page_events_df["page_type"].value_counts().to_dict()

    # Build result row
    result = {}
    for page_type in [
        "portal",
        "learn",
        "manage",
        "assess",
        "prevent",
        "feed",
        "settings",
        "other",
    ]:
        result[f"{page_type}_opens"] = counts.get(page_type, 0)

    result["total_opens"] = sum(counts.values())

    return pd.DataFrame([result])


def aggregate_page_opens_by_date(
    page_events_df: pd.DataFrame, freq: str = "D", tz: str = "America/New_York"
) -> pd.DataFrame:
    """
    Aggregate page opens by date.

    Parameters
    ----------
    page_events_df : pd.DataFrame
        DataFrame from extract_page_open_events()
    freq : str, default='D'
        Frequency: 'D' (daily), 'W' (weekly), 'M' (monthly)
    tz : str, default='America/New_York'
        Timezone for date conversion

    Returns
    -------
    pd.DataFrame
        Time series of page opens
    """
    if page_events_df.empty or "timestamp" not in page_events_df.columns:
        return pd.DataFrame()

    df = page_events_df.copy()

    # Convert timestamp to datetime
    df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df["datetime"] = df["datetime"].dt.tz_convert(tz)

    # Extract period
    if freq == "D":
        df["period"] = df["datetime"].dt.date
    elif freq == "W":
        df["period"] = df["datetime"].dt.to_period("W").astype(str)
    elif freq == "M":
        df["period"] = df["datetime"].dt.to_period("M").astype(str)
    else:
        raise ValueError(f"Unsupported frequency: {freq}")

    # Aggregate by period and page type
    timeline = df.groupby(["period", "page_type"]).size().unstack(fill_value=0).reset_index()

    # Add total
    page_type_cols = [col for col in timeline.columns if col != "period"]
    if page_type_cols:
        timeline["total_opens"] = timeline[page_type_cols].sum(axis=1)

    return timeline


def calculate_time_per_page(page_events_df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate average time spent per page type.

    Parameters
    ----------
    page_events_df : pd.DataFrame
        DataFrame from extract_page_open_events()

    Returns
    -------
    pd.DataFrame
        Average duration per page type
    """
    if page_events_df.empty:
        return pd.DataFrame()

    # Filter to events with duration data
    df = page_events_df[page_events_df["duration_ms"].notna()].copy()

    if df.empty:
        return pd.DataFrame()

    # Convert to minutes
    df["duration_min"] = df["duration_ms"] / 60000

    # Aggregate by page type
    time_stats = (
        df.groupby("page_type").agg({"duration_min": ["mean", "sum", "count"]}).reset_index()
    )

    # Flatten column names
    time_stats.columns = ["page_type", "avg_duration_min", "total_duration_min", "page_opens"]

    return time_stats


def get_most_viewed_pages(page_events_df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """
    Get most frequently viewed pages.

    Parameters
    ----------
    page_events_df : pd.DataFrame
        DataFrame from extract_page_open_events()
    top_n : int, default=10
        Number of top pages to return

    Returns
    -------
    pd.DataFrame
        Top N pages by view count
    """
    if page_events_df.empty:
        return pd.DataFrame()

    # Count by page name
    page_counts = (
        page_events_df.groupby(["page_type", "page_name"]).size().reset_index(name="view_count")
    )

    # Sort and get top N
    top_pages = page_counts.sort_values("view_count", ascending=False).head(top_n)

    return top_pages


def calculate_page_engagement_ratio(page_events_df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate engagement ratio (assess/learn vs portal).

    Higher ratio indicates more engagement with content vs just viewing portal.

    Parameters
    ----------
    page_events_df : pd.DataFrame
        DataFrame from extract_page_open_events()

    Returns
    -------
    pd.DataFrame
        Engagement ratios
    """
    if page_events_df.empty:
        return pd.DataFrame()

    # Count by page type
    counts = page_events_df["page_type"].value_counts().to_dict()

    engagement_opens = counts.get("assess", 0) + counts.get("learn", 0) + counts.get("manage", 0)
    portal_opens = counts.get("portal", 0)
    total_opens = sum(counts.values())

    # Calculate ratio (avoid division by zero)
    engagement_ratio = engagement_opens / portal_opens if portal_opens > 0 else None

    return pd.DataFrame(
        [
            {
                "engagement_opens": engagement_opens,
                "portal_opens": portal_opens,
                "total_opens": total_opens,
                "engagement_ratio": engagement_ratio,
            }
        ]
    )
