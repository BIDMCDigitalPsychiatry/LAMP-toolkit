"""
Significant location detection from GPS data.

Clusters GPS points to identify significant locations where the
participant spends time, ranked by total duration.
"""

from typing import Optional, Union, Dict

import numpy as np
import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_gps


# Default clustering parameters
DEFAULT_COORDINATE_PRECISION = 3  # Decimal places for rounding coordinates
DEFAULT_MIN_CLUSTER_PROPORTION = 0.01  # Minimum proportion to be significant
DEFAULT_MAX_MERGE_DISTANCE_M = 300  # Max distance to merge nearby clusters


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate haversine distance between two points in meters.

    Parameters
    ----------
    lat1, lon1 : float
        First coordinate in degrees.
    lat2, lon2 : float
        Second coordinate in degrees.

    Returns
    -------
    float
        Distance in meters.
    """
    import math

    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))

    return 6371000 * c  # Earth radius in meters


def _calculate_location_duration(
    df: pd.DataFrame,
    cluster_id: int,
) -> int:
    """
    Calculate total duration spent at a location cluster.

    Uses the time between consecutive GPS readings to estimate
    duration, attributing time to the cluster of the reading.

    Parameters
    ----------
    df : pd.DataFrame
        GPS data with 'timestamp' and 'cluster' columns.
    cluster_id : int
        The cluster ID to calculate duration for.

    Returns
    -------
    int
        Duration in milliseconds.
    """
    # Sort by timestamp
    df_sorted = df.sort_values("timestamp").reset_index(drop=True)

    if len(df_sorted) < 2:
        return 0

    # Calculate time to next reading for each point
    df_sorted["time_delta"] = df_sorted["timestamp"].shift(-1) - df_sorted["timestamp"]

    # For points in this cluster, sum the time deltas
    # (each point "owns" the time until the next reading)
    cluster_mask = df_sorted["cluster"] == cluster_id
    total_duration = df_sorted.loc[cluster_mask, "time_delta"].sum()

    # Handle NaN from last point
    if pd.isna(total_duration):
        total_duration = 0

    return int(total_duration)


def _merge_nearby_clusters(
    clusters: list,
    max_distance_m: float,
) -> list:
    """
    Merge clusters that are closer than max_distance_m.

    Merges smaller clusters into larger ones based on proportion.

    Parameters
    ----------
    clusters : list
        List of cluster dicts with latitude, longitude, proportion, duration_ms.
    max_distance_m : float
        Maximum distance in meters to merge clusters.

    Returns
    -------
    list
        Merged cluster list with updated proportions and durations.
    """
    if len(clusters) <= 1:
        return clusters

    # Sort by proportion descending (largest first)
    clusters = sorted(clusters, key=lambda x: x["proportion"], reverse=True)

    merged = []
    for cluster in clusters:
        if cluster["proportion"] <= 0:
            continue

        # Check if this cluster should merge with any existing merged cluster
        should_merge = False
        for m_cluster in merged:
            dist = haversine_m(
                cluster["latitude"],
                cluster["longitude"],
                m_cluster["latitude"],
                m_cluster["longitude"],
            )
            if dist < max_distance_m:
                # Merge into the larger cluster
                m_cluster["proportion"] += cluster["proportion"]
                m_cluster["duration_ms"] += cluster["duration_ms"]
                should_merge = True
                break

        if not should_merge:
            merged.append(cluster.copy())

    # Re-rank by proportion
    merged = sorted(merged, key=lambda x: x["proportion"], reverse=True)
    for i, cluster in enumerate(merged):
        cluster["rank"] = i

    return merged


def _compute_significant_locations_single(
    gps_data: pd.DataFrame,
    precision: int = DEFAULT_COORDINATE_PRECISION,
    min_proportion: float = DEFAULT_MIN_CLUSTER_PROPORTION,
    max_merge_distance: float = DEFAULT_MAX_MERGE_DISTANCE_M,
) -> pd.DataFrame:
    """Compute significant locations for a single time window (internal)."""
    if gps_data.empty:
        return pd.DataFrame(columns=["latitude", "longitude", "rank", "proportion", "duration_ms"])

    # Work with a copy
    df = gps_data.copy()

    # Round coordinates to create clusters
    df["lat_round"] = df["latitude"].round(precision)
    df["lon_round"] = df["longitude"].round(precision)

    # Count points per cluster
    cluster_counts = df.groupby(["lat_round", "lon_round"]).size().reset_index(name="count")
    total_points = len(df)

    # Filter by minimum proportion (use > like cortex, not >=)
    # This ensures clusters need MORE than min_count points, filtering out
    # transient travel points that only appear once or twice
    min_count = int(min_proportion * total_points)
    cluster_counts = cluster_counts[cluster_counts["count"] > min_count]

    if cluster_counts.empty:
        return pd.DataFrame(columns=["latitude", "longitude", "rank", "proportion", "duration_ms"])

    # Sort by count descending
    cluster_counts = cluster_counts.sort_values("count", ascending=False).reset_index(drop=True)

    # Assign cluster IDs to original data
    df["cluster"] = -1
    for idx, row in cluster_counts.iterrows():
        mask = (df["lat_round"] == row["lat_round"]) & (df["lon_round"] == row["lon_round"])
        df.loc[mask, "cluster"] = idx

    # Calculate duration for each cluster
    clusters = []
    total_clustered_points = df[df["cluster"] >= 0].shape[0]

    for idx, row in cluster_counts.iterrows():
        duration = _calculate_location_duration(df, idx)
        clusters.append(
            {
                "latitude": row["lat_round"],
                "longitude": row["lon_round"],
                "proportion": (
                    row["count"] / total_clustered_points if total_clustered_points > 0 else 0
                ),
                "duration_ms": duration,
                "rank": idx,
            }
        )

    # Merge nearby clusters
    clusters = _merge_nearby_clusters(clusters, max_merge_distance)

    # Normalize proportions to sum to 1
    total_proportion = sum(c["proportion"] for c in clusters)
    if total_proportion > 0:
        for cluster in clusters:
            cluster["proportion"] = cluster["proportion"] / total_proportion

    return pd.DataFrame(clusters)


def significant_locations(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    precision: int = DEFAULT_COORDINATE_PRECISION,
    min_proportion: float = DEFAULT_MIN_CLUSTER_PROPORTION,
    max_merge_distance: float = DEFAULT_MAX_MERGE_DISTANCE_M,
) -> Union[pd.DataFrame, Dict]:
    """
    Identify significant locations from GPS data.

    Clusters GPS points by rounding coordinates and counting frequency.
    Returns locations ranked by time spent (rank 0 = most time = "home").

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
        If provided, returns count of significant locations per window.
    precision : int, optional
        Decimal places for coordinate rounding. Higher = finer clusters.
        Default is 3 (~111m resolution).
    min_proportion : float, optional
        Minimum proportion of points for a cluster to be significant.
        Default is 0.01 (1%).
    max_merge_distance : float, optional
        Maximum distance in meters to merge nearby clusters.
        Default is 300m.

    Returns
    -------
    pd.DataFrame or dict
        If resolution is None: DataFrame with columns latitude, longitude,
        rank, proportion, duration_ms.

        If resolution is provided: Dict with 'data' list of
        {'timestamp': ..., 'value': location_count} for each window.

    Examples
    --------
    >>> # Simple usage with participant ID
    >>> result = significant_locations(id='U123', start=START, end=END)
    >>> print(f"Found {len(result['data'])} locations")

    >>> # With pre-loaded data
    >>> locs_df = significant_locations(data=gps_df)
    >>> print(locs_df)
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

    # No resolution: return raw location data
    if resolution is None:
        locs_df = _compute_significant_locations_single(
            gps_data, precision, min_proportion, max_merge_distance
        )
        if id is not None:
            return {
                "timestamp": start,
                "duration": end - start,
                "data": locs_df.to_dict("records") if not locs_df.empty else [],
            }
        return locs_df

    # Resolution mode: return location count per window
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

        locs_df = _compute_significant_locations_single(
            window_data, precision, min_proportion, max_merge_distance
        )
        value = len(locs_df) if not locs_df.empty else 0

        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
