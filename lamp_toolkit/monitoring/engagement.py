"""
Engagement monitoring and tracking.

Tracks participant engagement through login events, activity completions,
and identifies disengaged participants.

Functions accept either:
- A participant ID (str) - fetches data from LAMP API
- A DataFrame - uses data directly
"""

import pandas as pd
from typing import List, Dict, Optional, Union
from datetime import datetime, date

try:
    import LAMP

    LAMP_AVAILABLE = True
except ImportError:
    LAMP_AVAILABLE = False

from lamp_toolkit.core import now as now_epoch, MS_IN_DAY


def _resolve_activity_events(
    data: Union[str, pd.DataFrame],
) -> pd.DataFrame:
    """
    Resolve activity events from either participant ID or DataFrame.
    """
    if isinstance(data, pd.DataFrame):
        return data

    if isinstance(data, str):
        if not LAMP_AVAILABLE:
            raise ImportError(
                "LAMP-core package is required when passing participant ID. "
                "Install with: pip install LAMP-core"
            )

        events = LAMP.ActivityEvent.all_by_participant(data)["data"]

        if not events:
            return pd.DataFrame()

        return pd.DataFrame(events)

    raise TypeError(f"Expected str or DataFrame, got {type(data)}")


def _resolve_analytics_data(
    data: Union[str, pd.DataFrame], start_time: Optional[int] = None, end_time: Optional[int] = None
) -> pd.DataFrame:
    """
    Resolve analytics sensor data from either participant ID or DataFrame.
    """
    if isinstance(data, pd.DataFrame):
        return data

    if isinstance(data, str):
        if not LAMP_AVAILABLE:
            raise ImportError(
                "LAMP-core package is required when passing participant ID. "
                "Install with: pip install LAMP-core"
            )

        events = LAMP.SensorEvent.all_by_participant(
            data, origin="lamp.analytics", _from=start_time, to=end_time
        )["data"]

        if not events:
            return pd.DataFrame()

        # Convert to DataFrame with flattened data
        rows = []
        for event in events:
            row = {"timestamp": event.get("timestamp")}
            if "data" in event and isinstance(event["data"], dict):
                row.update(event["data"])
            rows.append(row)

        return pd.DataFrame(rows)

    raise TypeError(f"Expected str or DataFrame, got {type(data)}")


def calculate_days_since_last_login(
    data: Union[str, pd.DataFrame],
) -> Optional[int]:
    """
    Calculate days since last login event.

    Parameters
    ----------
    data : str or pd.DataFrame
        Either a participant ID (str) to fetch from LAMP, or analytics DataFrame

    Returns
    -------
    int or None
        Days since last login, or None if no login events found

    Examples
    --------
    >>> # From participant ID
    >>> days = calculate_days_since_last_login('U1234567890')

    >>> # From DataFrame
    >>> days = calculate_days_since_last_login(analytics_df)
    """
    analytics_data = _resolve_analytics_data(data)

    if analytics_data.empty:
        return None

    # Filter for login events
    login_events = (
        analytics_data[
            analytics_data.apply(
                lambda row: (
                    row.get("data", {}).get("type") == "login"
                    if isinstance(row.get("data"), dict)
                    else False
                ),
                axis=1,
            )
        ]
        if "data" in analytics_data.columns
        else pd.DataFrame()
    )

    # Handle case where data is already extracted
    if login_events.empty and "type" in analytics_data.columns:
        login_events = analytics_data[analytics_data["type"] == "login"]

    if login_events.empty:
        return None

    # Get most recent timestamp
    most_recent = login_events["timestamp"].max()
    now = now_epoch()
    days_since = (now - most_recent) / MS_IN_DAY

    return int(days_since)


def get_login_frequency(analytics_data: pd.DataFrame, days_back: int = 30) -> Dict:
    """
    Calculate login frequency metrics.

    Parameters
    ----------
    analytics_data : pd.DataFrame
        Analytics sensor data
    days_back : int, default=30
        Number of days to look back

    Returns
    -------
    dict
        Login frequency metrics:
        - total_logins
        - unique_login_days
        - days_with_no_login
        - avg_logins_per_day
        - longest_gap_days
    """
    if analytics_data.empty:
        return {
            "total_logins": 0,
            "unique_login_days": 0,
            "days_with_no_login": days_back,
            "avg_logins_per_day": 0.0,
            "longest_gap_days": None,
        }

    # Calculate time range
    end_time = now_epoch()
    start_time = end_time - (days_back * MS_IN_DAY)

    # Filter by time range
    df = analytics_data[
        (analytics_data["timestamp"] >= start_time) & (analytics_data["timestamp"] <= end_time)
    ].copy()

    # Filter for login events
    if "type" in df.columns:
        login_df = df[df["type"] == "login"]
    elif "data" in df.columns:
        login_df = df[
            df.apply(
                lambda row: (
                    row.get("data", {}).get("type") == "login"
                    if isinstance(row.get("data"), dict)
                    else False
                ),
                axis=1,
            )
        ]
    else:
        login_df = pd.DataFrame()

    if login_df.empty:
        return {
            "total_logins": 0,
            "unique_login_days": 0,
            "days_with_no_login": days_back,
            "avg_logins_per_day": 0.0,
            "longest_gap_days": None,
        }

    # Convert to dates
    login_df["date"] = pd.to_datetime(login_df["timestamp"], unit="ms").dt.date

    # Calculate metrics
    total_logins = len(login_df)
    unique_login_days = login_df["date"].nunique()
    days_with_no_login = days_back - unique_login_days
    avg_logins_per_day = total_logins / days_back if days_back > 0 else 0

    # Calculate longest gap
    sorted_timestamps = sorted(login_df["timestamp"])
    gaps = []
    for i in range(1, len(sorted_timestamps)):
        gap_ms = sorted_timestamps[i] - sorted_timestamps[i - 1]
        gap_days = gap_ms / MS_IN_DAY
        gaps.append(gap_days)

    longest_gap_days = max(gaps) if gaps else None

    return {
        "total_logins": total_logins,
        "unique_login_days": unique_login_days,
        "days_with_no_login": days_with_no_login,
        "avg_logins_per_day": avg_logins_per_day,
        "longest_gap_days": longest_gap_days,
    }


def calculate_days_since_last_activity(
    data: Union[str, pd.DataFrame],
) -> Union[int, str]:
    """
    Calculate days since last activity completion.

    Parameters
    ----------
    data : str or pd.DataFrame
        Either a participant ID (str) to fetch from LAMP, or activity events DataFrame

    Returns
    -------
    int or str
        Number of days since last activity, or 'NA' if no activities

    Examples
    --------
    >>> # From participant ID
    >>> days = calculate_days_since_last_activity('U1234567890')

    >>> # From DataFrame
    >>> days = calculate_days_since_last_activity(activity_df)
    """
    activity_events = _resolve_activity_events(data)

    if activity_events.empty:
        return "NA"

    if "timestamp" not in activity_events.columns:
        return "NA"

    last_timestamp = activity_events["timestamp"].max()
    now = now_epoch()
    days_since = (now - last_timestamp) // MS_IN_DAY

    return int(days_since)


def get_engagement_timeline(
    analytics_data: pd.DataFrame, activity_events: pd.DataFrame, days_back: int = 30
) -> pd.DataFrame:
    """
    Get daily engagement timeline.

    Tracks daily logins and activity completions.

    Parameters
    ----------
    analytics_data : pd.DataFrame
        Analytics sensor data
    activity_events : pd.DataFrame
        Activity events
    days_back : int, default=30
        Number of days to look back

    Returns
    -------
    pd.DataFrame
        Daily engagement with columns:
        - date
        - login_count
        - activity_count
        - any_engagement
    """
    end_time = now_epoch()
    start_time = end_time - (days_back * MS_IN_DAY)

    # Create date range
    date_range = pd.date_range(
        start=pd.Timestamp.fromtimestamp(start_time / 1000),
        end=pd.Timestamp.fromtimestamp(end_time / 1000),
        freq="D",
    )

    timeline_data = []

    # Process login events
    login_dates = set()
    if not analytics_data.empty and "timestamp" in analytics_data.columns:
        if "type" in analytics_data.columns:
            login_df = analytics_data[analytics_data["type"] == "login"]
        else:
            login_df = analytics_data

        if not login_df.empty:
            login_df = login_df[
                (login_df["timestamp"] >= start_time) & (login_df["timestamp"] <= end_time)
            ].copy()
            login_df["date"] = pd.to_datetime(login_df["timestamp"], unit="ms").dt.date
            login_counts = login_df.groupby("date").size().to_dict()
        else:
            login_counts = {}
    else:
        login_counts = {}

    # Process activity events
    if not activity_events.empty and "timestamp" in activity_events.columns:
        act_df = activity_events[
            (activity_events["timestamp"] >= start_time)
            & (activity_events["timestamp"] <= end_time)
        ].copy()
        act_df["date"] = pd.to_datetime(act_df["timestamp"], unit="ms").dt.date
        activity_counts = act_df.groupby("date").size().to_dict()
    else:
        activity_counts = {}

    for date in date_range:
        date_only = date.date()
        login_count = login_counts.get(date_only, 0)
        activity_count = activity_counts.get(date_only, 0)

        timeline_data.append(
            {
                "date": date_only,
                "login_count": login_count,
                "activity_count": activity_count,
                "any_engagement": login_count > 0 or activity_count > 0,
            }
        )

    return pd.DataFrame(timeline_data)


def calculate_engagement_score(
    analytics_data: pd.DataFrame,
    activity_events: pd.DataFrame,
    gps_dq: Optional[float] = None,
    days_back: int = 7,
) -> Dict:
    """
    Calculate composite engagement score.

    Combines multiple engagement metrics into a single score (0-100).

    Parameters
    ----------
    analytics_data : pd.DataFrame
        Analytics sensor data
    activity_events : pd.DataFrame
        Activity events
    gps_dq : float or None, optional
        GPS data quality (0-1)
    days_back : int, default=7
        Number of days for calculation

    Returns
    -------
    dict
        Engagement metrics including composite score
    """
    # Get metrics
    login_freq = get_login_frequency(analytics_data, days_back=days_back)
    days_since_login = calculate_days_since_last_login(analytics_data)
    days_since_activity = calculate_days_since_last_activity(activity_events)

    # Calculate component scores (0-100)
    login_score = (
        min(100, (login_freq["unique_login_days"] / days_back) * 100) if days_back > 0 else 0
    )

    if isinstance(days_since_activity, int):
        activity_score = (
            100 if days_since_activity == 0 else max(0, 100 - (days_since_activity * 10))
        )
    else:
        activity_score = 0

    gps_score = (gps_dq * 100) if gps_dq is not None else 0

    # Composite score (weighted average)
    engagement_score = (
        login_score * 0.3  # 30% weight on logins
        + activity_score * 0.4  # 40% weight on activities
        + gps_score * 0.3  # 30% weight on GPS DQ
    )

    return {
        "engagement_score": round(engagement_score, 1),
        "login_score": round(login_score, 1),
        "activity_score": round(activity_score, 1),
        "gps_score": round(gps_score, 1),
        "days_since_login": days_since_login,
        "days_since_activity": days_since_activity,
        "unique_login_days": login_freq["unique_login_days"],
        "gps_dq": gps_dq,
    }


def identify_disengaged(
    analytics_data: pd.DataFrame,
    activity_events: pd.DataFrame,
    gps_dq: Optional[float] = None,
    days_without_activity: int = 7,
    days_without_login: int = 3,
    gps_dq_threshold: float = 0.5,
) -> Dict:
    """
    Identify if participant is disengaged based on multiple criteria.

    Parameters
    ----------
    analytics_data : pd.DataFrame
        Analytics sensor data
    activity_events : pd.DataFrame
        Activity events
    gps_dq : float or None, optional
        GPS data quality (0-1)
    days_without_activity : int, default=7
        Flag if no activity in this many days
    days_without_login : int, default=3
        Flag if no login in this many days
    gps_dq_threshold : float, default=0.5
        Flag if GPS DQ below this threshold

    Returns
    -------
    dict
        Disengagement flags
    """
    days_since_login = calculate_days_since_last_login(analytics_data)
    days_since_activity = calculate_days_since_last_activity(activity_events)

    disengagement_reasons = []

    if isinstance(days_since_activity, int) and days_since_activity >= days_without_activity:
        disengagement_reasons.append(f"No activity in {days_since_activity} days")

    if days_since_login is not None and days_since_login >= days_without_login:
        disengagement_reasons.append(f"No login in {days_since_login} days")

    if gps_dq is not None and gps_dq < gps_dq_threshold:
        disengagement_reasons.append(f"Low GPS DQ ({gps_dq:.1%})")

    is_disengaged = len(disengagement_reasons) > 0

    return {
        "days_since_login": days_since_login,
        "days_since_activity": days_since_activity,
        "gps_dq": gps_dq,
        "is_disengaged": is_disengaged,
        "disengagement_reasons": (
            "; ".join(disengagement_reasons) if disengagement_reasons else None
        ),
    }
