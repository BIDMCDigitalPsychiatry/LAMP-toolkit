"""
Trip duration calculation.

Calculates total time spent traveling from trip data.
"""

from typing import Dict, Optional, Union

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_gps
from lamp_toolkit.features.location.trips import _compute_trips_single


def _compute_trip_duration_single(gps_data: pd.DataFrame, **trips_kwargs) -> Optional[int]:
    """Compute trip duration for a single time window."""
    if gps_data.empty:
        return None

    trips_df = _compute_trips_single(gps_data, **trips_kwargs)

    if trips_df.empty:
        return 0

    if "duration_ms" not in trips_df.columns:
        # Calculate from start/end if duration_ms not present
        if "start" in trips_df.columns and "end" in trips_df.columns:
            return int((trips_df["end"] - trips_df["start"]).sum())
        return None

    return int(trips_df["duration_ms"].sum())


def trip_duration(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    **trips_kwargs,
) -> Union[Optional[int], Dict]:
    """
    Calculate total time spent traveling from trips.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches GPS data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded GPS data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
    **trips_kwargs
        Additional arguments passed to trips().

    Returns
    -------
    int, None, or dict
        - If resolution is None: Total travel time (ms), or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        gps_data = fetch_gps(id, start, end)
    elif data is not None:
        gps_data = data
        if not gps_data.empty and "timestamp" in gps_data.columns:
            if start is None:
                start = int(gps_data["timestamp"].min())
            if end is None:
                end = int(gps_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    if resolution is None:
        return _compute_trip_duration_single(gps_data, **trips_kwargs)

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if gps_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (gps_data["timestamp"] >= window_start) & (gps_data["timestamp"] < window_end)
            window_data = gps_data[mask]
        value = _compute_trip_duration_single(window_data, **trips_kwargs)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
