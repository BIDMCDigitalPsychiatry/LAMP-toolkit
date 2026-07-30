"""
Call duration calculation from telephony data.

Calculates total time spent on phone calls, with optional filtering by direction and source.
"""

from typing import Dict, Literal, Optional, Union

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_telephony


def _compute_call_duration_single(
    telephony_data: pd.DataFrame,
    direction: Literal["all", "incoming", "outgoing"] = "all",
) -> Optional[int]:
    """Compute call duration for a single time window."""
    if telephony_data.empty:
        return None

    # SensorKit data has 'duration' as total phone duration (already aggregated)
    if "duration" not in telephony_data.columns:
        return None

    # SensorKit doesn't have direction breakdown for duration, return total
    if direction == "all":
        return int(telephony_data["duration"].sum())
    elif direction in ("incoming", "outgoing"):
        # Direct telephony has type column for direction
        if "type" not in telephony_data.columns:
            # SensorKit doesn't break down duration by direction
            return None
        filtered = telephony_data[telephony_data["type"] == direction]
        if filtered.empty:
            return 0
        return int(filtered["duration"].sum())
    else:
        raise ValueError(
            f"Invalid direction: {direction}. Must be 'all', 'incoming', or 'outgoing'."
        )


def call_duration(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    direction: Literal["all", "incoming", "outgoing"] = "all",
    source: Optional[Literal["all", "telephony", "sensorkit"]] = "all",
) -> Union[Optional[int], Dict]:
    """
    Calculate total call duration.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches telephony data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded telephony data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
    direction : str, optional
        Which calls to include: "all", "incoming", or "outgoing".
        Default is "all".
    source : str, optional
        Data source to use: "all", "telephony" (direct logs), or "sensorkit" (aggregated).
        Default is "all".

    Returns
    -------
    int, None, or dict
        - If resolution is None: Total call duration (ms), or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        telephony_data = fetch_telephony(id, start, end)
    elif data is not None:
        telephony_data = data
        if not telephony_data.empty and "timestamp" in telephony_data.columns:
            if start is None:
                start = int(telephony_data["timestamp"].min())
            if end is None:
                end = int(telephony_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # Filter by source if specified
    if source != "all" and not telephony_data.empty and "source" in telephony_data.columns:
        telephony_data = telephony_data[telephony_data["source"] == source].copy()

    if resolution is None:
        return _compute_call_duration_single(telephony_data, direction)

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if telephony_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (telephony_data["timestamp"] >= window_start) & (
                telephony_data["timestamp"] < window_end
            )
            window_data = telephony_data[mask]
        value = _compute_call_duration_single(window_data, direction)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
