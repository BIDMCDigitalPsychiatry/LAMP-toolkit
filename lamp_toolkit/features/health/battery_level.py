"""
Battery level calculation from device state data.

Calculates mean battery level over a time period.
"""

import statistics
from typing import Dict, Optional, Union

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_device_state


def _compute_battery_level_single(device_state_data: pd.DataFrame) -> Optional[float]:
    """Compute mean battery level for a single time window."""
    if device_state_data.empty:
        return None

    if "battery_level" not in device_state_data.columns:
        return None

    battery_levels = device_state_data["battery_level"].dropna().tolist()

    if len(battery_levels) == 0:
        return None

    return statistics.mean(battery_levels)


def battery_level(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[float], Dict]:
    """
    Calculate mean battery level from device state data.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches device state data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded device state data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).

    Returns
    -------
    float, None, or dict
        - If resolution is None: Mean battery level, or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        device_data = fetch_device_state(id, start, end)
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
        return _compute_battery_level_single(device_data)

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
        value = _compute_battery_level_single(window_data)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
