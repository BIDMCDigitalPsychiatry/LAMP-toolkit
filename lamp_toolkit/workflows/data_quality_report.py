"""
Complete workflow for generating data quality reports.

Provides simplified workflow functions that combine multiple
monitoring functions into single operations.
"""

import pandas as pd
from typing import Optional, List, Dict

from lamp_toolkit.monitoring.data_quality import (
    calculate_gps_dq_past_24h,
    calculate_days_since_dq_threshold,
    generate_dq_summary,
)
from lamp_toolkit.monitoring.engagement import (
    calculate_days_since_last_activity,
    calculate_days_since_last_login,
)


def run_dq_report(
    participant_data: Dict[str, Dict[str, pd.DataFrame]],
    output_file: Optional[str] = None,
    gps_dq_threshold: float = 0.5,
    lookback_days: int = 7,
) -> pd.DataFrame:
    """
    Run complete data quality report workflow.

    Parameters
    ----------
    participant_data : dict
        Dictionary mapping participant_id to dict with keys:
        - 'gps': GPS sensor DataFrame
        - 'accelerometer': Accelerometer DataFrame (optional)
        - 'analytics': Analytics DataFrame (optional)
        - 'activity_events': Activity events DataFrame (optional)
    output_file : str or None, optional
        Output CSV file path. If None, doesn't save.
    gps_dq_threshold : float, default=0.5
        GPS data quality threshold for flagging
    lookback_days : int, default=7
        Days to look back for DQ threshold calculation

    Returns
    -------
    pd.DataFrame
        Report with columns:
        - participant_id
        - gps_dq_past_24h
        - days_since_gps_dq_threshold
        - days_since_last_activity
        - is_flagged
    """
    results = []

    for participant_id, data in participant_data.items():
        gps_data = data.get("gps", pd.DataFrame())
        accelerometer_data = data.get("accelerometer")
        analytics_data = data.get("analytics", pd.DataFrame())
        activity_events = data.get("activity_events", pd.DataFrame())

        # Calculate GPS DQ
        gps_dq = calculate_gps_dq_past_24h(gps_data) if not gps_data.empty else None

        # Calculate days since DQ threshold
        days_since_threshold = (
            calculate_days_since_dq_threshold(
                gps_data, threshold=gps_dq_threshold, lookback_days=lookback_days
            )
            if not gps_data.empty
            else "NA"
        )

        # Calculate days since last activity
        days_since_activity = calculate_days_since_last_activity(activity_events)

        # Calculate days since last login
        days_since_login = calculate_days_since_last_login(analytics_data)

        # Determine if flagged
        is_flagged = False
        flag_reasons = []

        if gps_dq is not None and gps_dq < gps_dq_threshold:
            is_flagged = True
            flag_reasons.append(f"Low GPS DQ ({gps_dq:.1%})")

        if isinstance(days_since_activity, int) and days_since_activity > 7:
            is_flagged = True
            flag_reasons.append(f"No activity in {days_since_activity} days")

        results.append(
            {
                "participant_id": participant_id,
                "gps_dq_past_24h": gps_dq,
                "days_since_gps_dq_threshold": days_since_threshold,
                "days_since_last_activity": days_since_activity,
                "days_since_last_login": days_since_login,
                "is_flagged": is_flagged,
                "flag_reasons": "; ".join(flag_reasons) if flag_reasons else None,
            }
        )

    df = pd.DataFrame(results)

    # Save to CSV if requested
    if output_file:
        df.to_csv(output_file, index=False)

    return df


def quick_dq_check(
    gps_data: pd.DataFrame,
    activity_events: Optional[pd.DataFrame] = None,
    analytics_data: Optional[pd.DataFrame] = None,
) -> Dict:
    """
    Quick data quality check for a single participant.

    Parameters
    ----------
    gps_data : pd.DataFrame
        GPS sensor data
    activity_events : pd.DataFrame or None, optional
        Activity events
    analytics_data : pd.DataFrame or None, optional
        Analytics sensor data

    Returns
    -------
    dict
        Quick DQ summary
    """
    result = {
        "gps_dq_past_24h": None,
        "gps_dq_status": "unknown",
        "days_since_gps_dq_50pct": None,
        "last_activity_days": None,
        "activity_status": "unknown",
        "last_login_days": None,
        "overall_status": "unknown",
    }

    # GPS DQ
    gps_dq = calculate_gps_dq_past_24h(gps_data) if not gps_data.empty else None
    result["gps_dq_past_24h"] = gps_dq

    if gps_dq is not None:
        if gps_dq >= 0.5:
            result["gps_dq_status"] = "good"
        elif gps_dq >= 0.25:
            result["gps_dq_status"] = "warning"
        else:
            result["gps_dq_status"] = "poor"

    # Days since DQ > 50%
    days_since = calculate_days_since_dq_threshold(gps_data) if not gps_data.empty else "NA"
    result["days_since_gps_dq_50pct"] = days_since

    # Activity status
    if activity_events is not None and not activity_events.empty:
        days_since_activity = calculate_days_since_last_activity(activity_events)
        result["last_activity_days"] = days_since_activity

        if isinstance(days_since_activity, int):
            if days_since_activity <= 1:
                result["activity_status"] = "good"
            elif days_since_activity <= 7:
                result["activity_status"] = "warning"
            else:
                result["activity_status"] = "poor"

    # Login status
    if analytics_data is not None and not analytics_data.empty:
        days_since_login = calculate_days_since_last_login(analytics_data)
        result["last_login_days"] = days_since_login

    # Overall status
    statuses = [result["gps_dq_status"], result["activity_status"]]
    if "poor" in statuses:
        result["overall_status"] = "poor"
    elif "warning" in statuses:
        result["overall_status"] = "warning"
    elif all(s == "good" for s in statuses if s != "unknown"):
        result["overall_status"] = "good"

    return result


def generate_dq_summary_table(participant_data: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    """
    Generate summary table of DQ metrics for all participants.

    Parameters
    ----------
    participant_data : dict
        Dictionary mapping participant_id to sensor data dicts

    Returns
    -------
    pd.DataFrame
        Summary table with DQ metrics
    """
    summaries = []

    for participant_id, data in participant_data.items():
        gps_data = data.get("gps", pd.DataFrame())
        accelerometer_data = data.get("accelerometer")
        activity_events = data.get("activity_events")

        summary = generate_dq_summary(
            gps_data=gps_data,
            accelerometer_data=accelerometer_data,
            activity_events=activity_events,
        )

        summary["participant_id"] = participant_id
        summaries.append(summary)

    return pd.DataFrame(summaries)
