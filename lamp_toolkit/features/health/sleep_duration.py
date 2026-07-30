"""
Sleep duration calculation from HealthKit/Health Connect sleep data.

Calculates total time spent in bed, asleep, or awake.
"""

from typing import Optional, Literal, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_sleep


def _compute_sleep_duration_single(
    sleep_data: pd.DataFrame,
    duration_type: Literal["in_bed", "in_sleep", "in_awake"] = "in_bed",
) -> Optional[int]:
    """Compute sleep duration for a single time window."""
    if sleep_data.empty:
        return None

    if "representation" not in sleep_data.columns or "duration" not in sleep_data.columns:
        return None

    valid_types = ("in_bed", "in_sleep", "in_awake")
    if duration_type not in valid_types:
        raise ValueError(f"Invalid duration_type: {duration_type}. Must be one of {valid_types}.")

    # Filter by representation type
    filtered = sleep_data[sleep_data["representation"] == duration_type]

    if filtered.empty:
        return None

    # Remove duplicates based on timestamp (like cortex does)
    filtered = filtered[filtered["timestamp"] != filtered["timestamp"].shift()]

    return int(filtered["duration"].sum())


def sleep_duration(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    duration_type: Literal["in_bed", "in_sleep", "in_awake"] = "in_bed",
) -> Union[Optional[int], Dict]:
    """
    Calculate total sleep duration by type.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches sleep data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded sleep data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
    duration_type : str, optional
        Type of duration to calculate: "in_bed", "in_sleep", or "in_awake".
        Default is "in_bed".

    Returns
    -------
    int, None, or dict
        - If resolution is None: Total duration (ms), or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        sleep_data = fetch_sleep(id, start, end)
    elif data is not None:
        sleep_data = data
        if not sleep_data.empty and "timestamp" in sleep_data.columns:
            if start is None:
                start = int(sleep_data["timestamp"].min())
            if end is None:
                end = int(sleep_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    if resolution is None:
        return _compute_sleep_duration_single(sleep_data, duration_type)

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if sleep_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (sleep_data["timestamp"] >= window_start) & (
                sleep_data["timestamp"] < window_end
            )
            window_data = sleep_data[mask]
        value = _compute_sleep_duration_single(window_data, duration_type)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
