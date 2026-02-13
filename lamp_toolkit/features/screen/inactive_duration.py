"""
Inactive duration calculation.

Calculates the longest period of device inactivity based on
accelerometer jerk and screen state.
"""

from typing import Optional, List, Tuple, Union, Dict

import numpy as np
import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_accelerometer, fetch_device_state


def _calculate_jerk(acc_df: pd.DataFrame, threshold: int) -> pd.DataFrame:
    """Calculate jerk from accelerometer data."""
    acc_df = acc_df.copy()
    acc_df["timestamp_shift"] = acc_df["timestamp"].shift()
    acc_df = acc_df[acc_df["timestamp"] != acc_df["timestamp_shift"]]

    acc_df["dt"] = (acc_df["timestamp"] - acc_df["timestamp"].shift()).abs() / 1000
    acc_df["x_shift"] = acc_df["x"].shift()
    acc_df["y_shift"] = acc_df["y"].shift()
    acc_df["z_shift"] = acc_df["z"].shift()

    acc_df = acc_df[acc_df["dt"] < (threshold / 1000)]

    if len(acc_df) == 0:
        return pd.DataFrame()

    x_jerk = (acc_df["x"] - acc_df["x_shift"]) / acc_df["dt"]
    y_jerk = (acc_df["y"] - acc_df["y_shift"]) / acc_df["dt"]
    z_jerk = (acc_df["z"] - acc_df["z_shift"]) / acc_df["dt"]

    acc_df["jerk"] = np.sqrt(x_jerk.pow(2) + y_jerk.pow(2) + z_jerk.pow(2))
    acc_df = acc_df.dropna()

    return acc_df[["timestamp", "timestamp_shift", "jerk"]]


def _get_screen_off_bouts(ss_df: pd.DataFrame) -> List[Tuple[int, int]]:
    """Get bouts where screen is off (value == 0)."""
    ss_df = ss_df.copy()
    ss_df["next_timestamp"] = ss_df["timestamp"].shift(-1)

    # Screen off periods end when screen turns on
    off_periods = ss_df[ss_df["value"] == 0].dropna()

    if off_periods.empty:
        return []

    return [(int(row["timestamp"]), int(row["next_timestamp"]))
            for _, row in off_periods.iterrows()]


def _get_inactive_acc_bouts(
    jerk_df: pd.DataFrame,
    threshold: float
) -> List[Tuple[int, int]]:
    """Get bouts where jerk is below threshold."""
    jerk_df = jerk_df.copy()
    jerk_df["inactive"] = jerk_df["jerk"] <= threshold

    inactive = jerk_df[jerk_df["inactive"]]
    if inactive.empty:
        return []

    return [(int(row["timestamp_shift"]), int(row["timestamp"]))
            for _, row in inactive.iterrows()]


def _get_max_bout(
    bouts: List[Tuple[int, int]],
    gap_threshold: int
) -> Optional[Tuple[int, int]]:
    """Get the longest bout, merging nearby bouts."""
    if not bouts:
        return None

    # Sort by start time
    sorted_bouts = sorted(bouts, key=lambda x: x[0])

    # Merge nearby bouts
    merged = []
    current_start, current_end = sorted_bouts[0]

    for start, end in sorted_bouts[1:]:
        if start - current_end <= gap_threshold:
            current_end = max(current_end, end)
        else:
            merged.append((current_start, current_end))
            current_start, current_end = start, end

    merged.append((current_start, current_end))

    # Find longest
    if not merged:
        return None

    return max(merged, key=lambda x: x[1] - x[0])


def _max_intersection(
    acc_start: int,
    acc_end: int,
    ss_start: int,
    ss_end: int
) -> Optional[int]:
    """Calculate the intersection of two time periods."""
    intersection = min(acc_end, ss_end) - max(acc_start, ss_start)
    return int(intersection) if intersection > 0 else None


def _compute_inactive_duration_single(
    accelerometer_data: pd.DataFrame,
    screen_state_data: pd.DataFrame,
    jerk_threshold: int = 500,
    jerk_magnitude_threshold: float = 0.5,
    gap_threshold: int = 10000,
) -> Optional[int]:
    """Compute inactive duration for a single time window."""
    # Process screen state data
    if screen_state_data.empty:
        return None

    ss_df = screen_state_data.copy()

    # Handle column naming variations
    if "state" in ss_df.columns and "value" not in ss_df.columns:
        ss_df = ss_df.rename(columns={"state": "value"})

    if "value" not in ss_df.columns or "timestamp" not in ss_df.columns:
        return None

    ss_df = ss_df[["timestamp", "value"]].sort_values("timestamp").reset_index(drop=True)

    # Get screen off bouts (value == 0)
    ss_bouts = _get_screen_off_bouts(ss_df)
    if not ss_bouts:
        return None

    # Process accelerometer data
    if accelerometer_data.empty:
        return None

    required_cols = {"timestamp", "x", "y", "z"}
    if not required_cols.issubset(accelerometer_data.columns):
        return None

    acc_df = accelerometer_data[["timestamp", "x", "y", "z"]].copy()
    acc_df = acc_df.sort_values("timestamp").reset_index(drop=True)

    # Calculate jerk
    jerk_df = _calculate_jerk(acc_df, jerk_threshold)
    if jerk_df.empty:
        return None

    # Get low-jerk (inactive) bouts
    acc_bouts = _get_inactive_acc_bouts(jerk_df, jerk_magnitude_threshold)
    if not acc_bouts:
        return None

    # Find maximum overlapping inactive period
    ss_max = _get_max_bout(ss_bouts, gap_threshold)
    acc_max = _get_max_bout(acc_bouts, gap_threshold)

    if ss_max is None or acc_max is None:
        return None

    # Calculate intersection
    intersection = _max_intersection(acc_max[0], acc_max[1], ss_max[0], ss_max[1])

    return intersection


def inactive_duration(
    id: Optional[str] = None,
    accelerometer_data: Optional[pd.DataFrame] = None,
    screen_state_data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    jerk_threshold: int = 500,
    jerk_magnitude_threshold: float = 0.5,
    gap_threshold: int = 10000,
) -> Union[Optional[int], Dict]:
    """
    Calculate the longest inactive period.

    Inactivity is determined by combining:
    1. Low accelerometer jerk (device not moving)
    2. Screen off state

    The longest overlapping period of both conditions is returned.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches data from LAMP.
    accelerometer_data : pd.DataFrame, optional
        Pre-loaded accelerometer data with columns: timestamp, x, y, z.
    screen_state_data : pd.DataFrame, optional
        Pre-loaded screen state data with columns: timestamp, value (or state).
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
    jerk_threshold : int, optional
        Maximum time gap (ms) between accelerometer points for jerk
        calculation. Default is 500ms.
    jerk_magnitude_threshold : float, optional
        Jerk magnitude threshold (m/s^3) below which device is
        considered inactive. Default is 0.5.
    gap_threshold : int, optional
        Maximum gap (ms) between bouts to merge them. Default is 10000ms.

    Returns
    -------
    int, None, or dict
        - If resolution is None: Longest inactive duration (ms), or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        acc_data = fetch_accelerometer(id, start, end)
        ss_data = fetch_device_state(id, start, end)
    elif accelerometer_data is not None and screen_state_data is not None:
        acc_data = accelerometer_data
        ss_data = screen_state_data
        # Infer start/end from data if not provided
        timestamps = []
        if not acc_data.empty and 'timestamp' in acc_data.columns:
            timestamps.extend(acc_data['timestamp'].tolist())
        if not ss_data.empty and 'timestamp' in ss_data.columns:
            timestamps.extend(ss_data['timestamp'].tolist())
        if timestamps:
            if start is None:
                start = int(min(timestamps))
            if end is None:
                end = int(max(timestamps))
    else:
        raise ValueError("Must provide either 'id' or both 'accelerometer_data' and 'screen_state_data'")

    if resolution is None:
        return _compute_inactive_duration_single(
            acc_data, ss_data, jerk_threshold, jerk_magnitude_threshold, gap_threshold
        )

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if acc_data.empty:
            window_acc = pd.DataFrame()
        else:
            mask = (acc_data['timestamp'] >= window_start) & (acc_data['timestamp'] < window_end)
            window_acc = acc_data[mask]

        if ss_data.empty:
            window_ss = pd.DataFrame()
        else:
            mask = (ss_data['timestamp'] >= window_start) & (ss_data['timestamp'] < window_end)
            window_ss = ss_data[mask]

        value = _compute_inactive_duration_single(
            window_acc, window_ss, jerk_threshold, jerk_magnitude_threshold, gap_threshold
        )
        results.append({'timestamp': window_start, 'value': value})

    return {'timestamp': start, 'duration': end - start, 'resolution': resolution, 'data': results}
