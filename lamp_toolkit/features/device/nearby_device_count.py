"""
Nearby device count calculation.

Counts unique Bluetooth devices detected nearby.
"""

from typing import Optional, Union, Dict

import numpy as np
import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_nearby_devices


def _compute_nearby_device_count_single(nearby_device_data: pd.DataFrame) -> Optional[int]:
    """Compute nearby device count for a single time window."""
    if nearby_device_data.empty:
        return None

    if "type" not in nearby_device_data.columns or "address" not in nearby_device_data.columns:
        return None

    # Filter to Bluetooth devices only
    bluetooth_devices = nearby_device_data[nearby_device_data["type"] == "bluetooth"]

    if bluetooth_devices.empty:
        return None

    # Count unique addresses
    unique_count = len(np.unique(bluetooth_devices["address"]))

    return unique_count


def nearby_device_count(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[int], Dict]:
    """
    Count unique Bluetooth devices nearby.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches nearby device data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded nearby device data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).

    Returns
    -------
    int, None, or dict
        - If resolution is None: Number of unique devices, or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        device_data = fetch_nearby_devices(id, start, end)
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
        return _compute_nearby_device_count_single(device_data)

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
        value = _compute_nearby_device_count_single(window_data)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
