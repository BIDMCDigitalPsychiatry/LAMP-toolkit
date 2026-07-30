"""
Screen wakes calculation.

Counts the number of times the screen was woken up.
"""

from typing import Optional, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_device_usage


def _compute_screen_wakes_single(device_usage_data: pd.DataFrame) -> Optional[int]:
    """Compute screen wakes for a single time window."""
    if device_usage_data.empty:
        return None

    if "totalScreenWakes" not in device_usage_data.columns:
        return None

    return int(device_usage_data["totalScreenWakes"].sum())


def screen_wakes(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[int], Dict]:
    """
    Count the number of screen wake events.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches device usage data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded device usage data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).

    Returns
    -------
    int, None, or dict
        - If resolution is None: Total screen wakes, or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        device_data = fetch_device_usage(id, start, end)
    elif data is not None:
        device_data = data
        if not device_data.empty and "timestamp" in device_data.columns:
            if start is None:
                start = int(device_data["timestamp"].min())
            if end is None:
                end = int(device_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    if resolution is None:
        return _compute_screen_wakes_single(device_data)

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if device_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (device_data["timestamp"] >= window_start) & (
                device_data["timestamp"] < window_end
            )
            window_data = device_data[mask]
        value = _compute_screen_wakes_single(window_data)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
