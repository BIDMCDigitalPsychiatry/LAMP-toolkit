"""
Trip detection from GPS data.

Detects bouts of movement based on speed thresholds, returning
trip start/end times, distance, and duration.
"""

from typing import Optional, Union, Dict, List

import numpy as np
import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_gps


# Speed threshold in km/h - below this is considered stationary
SPEED_THRESHOLD_KMH = 10.0

# Time threshold in hours - gaps larger than this break a trip
TIME_GAP_THRESHOLD_HOURS = 0.167  # ~10 minutes


def haversine_km(
    lat1: np.ndarray,
    lon1: np.ndarray,
    lat2: np.ndarray,
    lon2: np.ndarray,
) -> np.ndarray:
    """
    Calculate haversine distance between arrays of coordinates.

    Parameters
    ----------
    lat1, lon1 : np.ndarray
        First set of coordinates in degrees.
    lat2, lon2 : np.ndarray
        Second set of coordinates in degrees.

    Returns
    -------
    np.ndarray
        Distances in kilometers.
    """
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    c = 2 * np.arcsin(np.sqrt(a))

    return 6371 * c  # Earth radius in km


def _compute_trips_single(
    gps_data: pd.DataFrame,
    speed_threshold: float = SPEED_THRESHOLD_KMH,
    time_gap_threshold: float = TIME_GAP_THRESHOLD_HOURS,
) -> pd.DataFrame:
    """Compute trips for a single time window (internal)."""
    if gps_data.empty:
        return pd.DataFrame(
            columns=[
                "start",
                "end",
                "distance_km",
                "duration_ms",
                "start_lat",
                "start_lon",
                "end_lat",
                "end_lon",
            ]
        )

    # Ensure sorted by timestamp
    df = gps_data.sort_values("timestamp").reset_index(drop=True).copy()

    if len(df) < 2:
        return pd.DataFrame(
            columns=[
                "start",
                "end",
                "distance_km",
                "duration_ms",
                "start_lat",
                "start_lon",
                "end_lat",
                "end_lon",
            ]
        )

    # Calculate time differences in hours
    df["dt_hours"] = (df["timestamp"] - df["timestamp"].shift()) / (1000 * 3600)

    # Calculate distances between consecutive points
    df["dx_km"] = haversine_km(
        df["latitude"].shift().values,
        df["longitude"].shift().values,
        df["latitude"].values,
        df["longitude"].values,
    )

    # Handle first row (no previous point)
    df.loc[0, "dt_hours"] = 0
    df.loc[0, "dx_km"] = 0

    # Calculate speed (km/h), avoiding division by zero
    df["speed"] = np.where(df["dt_hours"] > 0, df["dx_km"] / df["dt_hours"], 0)

    # Mark stationary points (low speed OR large time gap)
    df["stationary"] = (df["speed"] < speed_threshold) | (df["dt_hours"] > time_gap_threshold)

    # Find transitions between stationary and moving
    df["state_change"] = df["stationary"] != df["stationary"].shift()
    df.loc[0, "state_change"] = True  # First point is always a state "start"

    # Get indices where state changes
    transitions = df[df["state_change"]].index.tolist()

    # Extract trips (segments where stationary=False)
    trips_list = []

    for i in range(len(transitions)):
        start_idx = transitions[i]

        # Skip if this segment is stationary
        if df.loc[start_idx, "stationary"]:
            continue

        # Find end of this moving segment
        if i + 1 < len(transitions):
            end_idx = transitions[i + 1] - 1
        else:
            end_idx = len(df) - 1

        # Need at least 2 points for a trip
        if end_idx <= start_idx:
            continue

        # Calculate trip metrics
        trip_distance = df.loc[start_idx:end_idx, "dx_km"].sum()
        trip_start_time = df.loc[start_idx, "timestamp"]
        trip_end_time = df.loc[end_idx, "timestamp"]
        trip_duration = trip_end_time - trip_start_time

        # Skip very short trips (likely noise)
        if trip_distance < 0.05 or trip_duration < 60000:  # < 50m or < 1 min
            continue

        trips_list.append(
            {
                "start": int(trip_start_time),
                "end": int(trip_end_time),
                "distance_km": trip_distance,
                "duration_ms": int(trip_duration),
                "start_lat": df.loc[start_idx, "latitude"],
                "start_lon": df.loc[start_idx, "longitude"],
                "end_lat": df.loc[end_idx, "latitude"],
                "end_lon": df.loc[end_idx, "longitude"],
            }
        )

    if not trips_list:
        return pd.DataFrame(
            columns=[
                "start",
                "end",
                "distance_km",
                "duration_ms",
                "start_lat",
                "start_lon",
                "end_lat",
                "end_lon",
            ]
        )

    return pd.DataFrame(trips_list)


def trips(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    speed_threshold: float = SPEED_THRESHOLD_KMH,
    time_gap_threshold: float = TIME_GAP_THRESHOLD_HOURS,
) -> Union[pd.DataFrame, Dict]:
    """
    Detect trips (bouts of movement) from GPS data.

    A trip is defined as a continuous period where speed exceeds the
    threshold. Speed is calculated from consecutive GPS readings using
    haversine distance.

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
        If provided, returns count of trips per window.
    speed_threshold : float, optional
        Speed threshold in km/h. Points below this are stationary.
        Default is 10 km/h.
    time_gap_threshold : float, optional
        Time gap threshold in hours. Gaps larger than this break a trip.
        Default is ~10 minutes (0.167 hours).

    Returns
    -------
    pd.DataFrame or dict
        If resolution is None: DataFrame with columns start, end,
        distance_km, duration_ms, start_lat, start_lon, end_lat, end_lon.

        If resolution is provided: Dict with 'data' list of
        {'timestamp': ..., 'value': trip_count} for each window.

    Examples
    --------
    >>> # Simple usage with participant ID
    >>> result = trips(id='U123', start=START, end=END)
    >>> print(f"Found {len(result['data'])} trips")

    >>> # With pre-loaded data
    >>> trips_df = trips(data=gps_df)
    >>> print(trips_df)
    """
    # Resolve data source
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

    # No resolution: return raw trip data
    if resolution is None:
        trips_df = _compute_trips_single(gps_data, speed_threshold, time_gap_threshold)
        if id is not None:
            return {
                "timestamp": start,
                "duration": end - start,
                "data": trips_df.to_dict("records") if not trips_df.empty else [],
            }
        return trips_df

    # Resolution mode: return trip count per window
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

        trips_df = _compute_trips_single(window_data, speed_threshold, time_gap_threshold)
        value = len(trips_df) if not trips_df.empty else 0

        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
