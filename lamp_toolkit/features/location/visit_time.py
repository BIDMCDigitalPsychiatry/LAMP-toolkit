"""
Visit time calculation.

Calculates time spent at different location categories.
"""

from typing import Optional, Literal, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_visits


def _compute_visit_time_single(
    visits_data: pd.DataFrame,
    category: Literal["gym", "home", "school", "work", "other"],
) -> Optional[int]:
    """Compute visit time for a single time window."""
    if visits_data.empty:
        return None

    required_cols = {
        "locationCategoryRepresentation",
        "arrivalDateInterval",
        "departureDateInterval",
    }
    if not required_cols.issubset(visits_data.columns):
        return None

    # Map 'other' to 'unknown' (internal representation)
    filter_category = "unknown" if category == "other" else category

    total_time = 0
    for _, row in visits_data.iterrows():
        if row.get("locationCategoryRepresentation") == filter_category:
            arrival = row.get("arrivalDateInterval", {})
            departure = row.get("departureDateInterval", {})

            arrival_start = arrival.get("start", 0) if isinstance(arrival, dict) else 0
            departure_start = departure.get("start", 0) if isinstance(departure, dict) else 0

            duration = departure_start - arrival_start
            if duration > 0:
                total_time += duration

    return int(total_time) if total_time > 0 else None


def visit_time(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    category: Literal["gym", "home", "school", "work", "other"] = "home",
) -> Union[Optional[int], Dict]:
    """
    Calculate time spent at a location category.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches visits data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded visits data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
    category : str, optional
        Location category. One of: "gym", "home", "school", "work", "other".
        Default is "home".

    Returns
    -------
    int, None, or dict
        - If resolution is None: Total time at category (ms), or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        visits_data = fetch_visits(id, start, end)
    elif data is not None:
        visits_data = data
        if not visits_data.empty and "timestamp" in visits_data.columns:
            if start is None:
                start = int(visits_data["timestamp"].min())
            if end is None:
                end = int(visits_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    if resolution is None:
        return _compute_visit_time_single(visits_data, category)

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if visits_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (visits_data["timestamp"] >= window_start) & (
                visits_data["timestamp"] < window_end
            )
            window_data = visits_data[mask]
        value = _compute_visit_time_single(window_data, category)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
