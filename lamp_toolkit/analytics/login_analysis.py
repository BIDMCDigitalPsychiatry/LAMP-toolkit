"""
Login event analysis for mindLAMP analytics data.

Extracts and aggregates login events from lamp.analytics sensor,
including device type analysis and login frequency calculations.
"""

from typing import Dict, Optional

import pandas as pd

from lamp_toolkit.analytics.user_agent import (
    is_mobile_dashboard_access,
    parse_user_agents_dataframe,
)
from lamp_toolkit.core import MS_IN_DAY
from lamp_toolkit.core import now as now_epoch


def extract_login_events(
    analytics_data: pd.DataFrame,
    start_time: Optional[int] = None,
    end_time: Optional[int] = None,
    exclude_mobile_dashboard: bool = True,
) -> pd.DataFrame:
    """
    Extract login events from lamp.analytics data.

    Parameters
    ----------
    analytics_data : pd.DataFrame
        Analytics sensor data with columns: timestamp, type, device_type, user_agent
    start_time : int or None, optional
        Start time as epoch milliseconds
    end_time : int or None, optional
        End time as epoch milliseconds
    exclude_mobile_dashboard : bool, default=True
        If True, filters out dashboard logins from mobile devices

    Returns
    -------
    pd.DataFrame
        DataFrame with login events including parsed user agent info
    """
    if analytics_data.empty:
        return pd.DataFrame()

    df = analytics_data.copy()

    # Filter for login events
    if "type" in df.columns:
        df = df[df["type"] == "login"]
    elif "data" in df.columns:
        # Handle nested data
        df = df[
            df.apply(
                lambda row: (
                    row.get("data", {}).get("type") == "login"
                    if isinstance(row.get("data"), dict)
                    else False
                ),
                axis=1,
            )
        ]

    if df.empty:
        return df

    # Filter by time range
    if start_time and "timestamp" in df.columns:
        df = df[df["timestamp"] >= start_time]
    if end_time and "timestamp" in df.columns:
        df = df[df["timestamp"] <= end_time]

    if df.empty:
        return df

    # Parse user agents if column exists
    if "user_agent" in df.columns:
        df = parse_user_agents_dataframe(df, user_agent_col="user_agent")

    # Filter out mobile dashboard access if requested
    if (
        exclude_mobile_dashboard
        and "device_type" in df.columns
        and "operating_system" in df.columns
    ):
        mask = df.apply(
            lambda row: not is_mobile_dashboard_access(
                row.get("device_type", ""), row.get("operating_system", "")
            ),
            axis=1,
        )
        df = df[mask]

    return df


def aggregate_logins_by_device(
    login_df: pd.DataFrame, device_col: str = "device_type"
) -> pd.DataFrame:
    """
    Create summary of login counts by device type.

    Parameters
    ----------
    login_df : pd.DataFrame
        DataFrame from extract_login_events()
    device_col : str, default='device_type'
        Column name for device type

    Returns
    -------
    pd.DataFrame
        Summary with columns:
        - dashboard_logins
        - ios_logins
        - android_logins
        - total_logins
    """
    if login_df.empty or device_col not in login_df.columns:
        return pd.DataFrame(
            {"dashboard_logins": [0], "ios_logins": [0], "android_logins": [0], "total_logins": [0]}
        )

    # Count by device type
    device_counts = login_df[device_col].value_counts().to_dict()

    return pd.DataFrame(
        {
            "dashboard_logins": [device_counts.get("Dashboard", 0)],
            "ios_logins": [device_counts.get("iOS", 0)],
            "android_logins": [device_counts.get("Android", 0)],
            "total_logins": [len(login_df)],
        }
    )


def aggregate_logins_by_date(
    login_df: pd.DataFrame, freq: str = "D", tz: str = "America/New_York"
) -> pd.DataFrame:
    """
    Aggregate login counts by date.

    Parameters
    ----------
    login_df : pd.DataFrame
        DataFrame from extract_login_events()
    freq : str, default='D'
        Frequency for aggregation: 'D' (daily), 'W' (weekly), 'M' (monthly)
    tz : str, default='America/New_York'
        Timezone for date conversion

    Returns
    -------
    pd.DataFrame
        Aggregated DataFrame with columns:
        - date
        - login_count
    """
    if login_df.empty or "timestamp" not in login_df.columns:
        return pd.DataFrame(columns=["date", "login_count"])

    df = login_df.copy()

    # Convert timestamp to datetime
    df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df["datetime"] = df["datetime"].dt.tz_convert(tz)

    # Extract date based on frequency
    if freq == "D":
        df["date"] = df["datetime"].dt.date
    elif freq == "W":
        df["date"] = df["datetime"].dt.to_period("W").astype(str)
    elif freq == "M":
        df["date"] = df["datetime"].dt.to_period("M").astype(str)
    else:
        raise ValueError(f"Unsupported frequency: {freq}")

    # Aggregate
    result = df.groupby("date").size().reset_index(name="login_count")

    return result


def get_most_common_device(
    login_df: pd.DataFrame, device_col: str = "device_type", exclude_dashboard: bool = True
) -> Optional[str]:
    """
    Get most commonly used device type.

    Parameters
    ----------
    login_df : pd.DataFrame
        DataFrame from extract_login_events()
    device_col : str, default='device_type'
        Column name for device type
    exclude_dashboard : bool, default=True
        If True, only considers mobile devices (iOS, Android)

    Returns
    -------
    str or None
        Most common device type or None if no data
    """
    if login_df.empty or device_col not in login_df.columns:
        return None

    df = login_df.copy()

    # Filter out dashboard if requested
    if exclude_dashboard:
        df = df[df[device_col] != "Dashboard"]

    if df.empty:
        return None

    # Get most common
    return df[device_col].value_counts().idxmax()


def calculate_login_frequency_stats(login_df: pd.DataFrame, tz: str = "America/New_York") -> Dict:
    """
    Calculate login frequency statistics.

    Parameters
    ----------
    login_df : pd.DataFrame
        DataFrame from extract_login_events()
    tz : str, default='America/New_York'
        Timezone for date conversion

    Returns
    -------
    dict
        Statistics including:
        - total_logins
        - days_with_logins
        - avg_logins_per_day
        - first_login
        - last_login
        - days_since_last_login
    """
    if login_df.empty or "timestamp" not in login_df.columns:
        return {
            "total_logins": 0,
            "days_with_logins": 0,
            "avg_logins_per_day": 0,
            "first_login": None,
            "last_login": None,
            "days_since_last_login": None,
        }

    df = login_df.copy()

    # Convert to dates
    df["date"] = pd.to_datetime(df["timestamp"], unit="ms").dt.date

    total_logins = len(df)
    days_with_logins = df["date"].nunique()
    avg_logins = total_logins / days_with_logins if days_with_logins > 0 else 0

    first_login = df["timestamp"].min()
    last_login = df["timestamp"].max()
    days_since_last = (now_epoch() - last_login) // MS_IN_DAY

    return {
        "total_logins": total_logins,
        "days_with_logins": days_with_logins,
        "avg_logins_per_day": round(avg_logins, 2),
        "first_login": first_login,
        "last_login": last_login,
        "days_since_last_login": int(days_since_last),
    }
