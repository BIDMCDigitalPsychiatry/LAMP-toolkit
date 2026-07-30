"""
Call degree (unique contacts) calculation from telephony data.

Counts the number of unique contacts called, with optional filtering by direction.
"""

from typing import Optional, Literal, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_telephony


def _compute_call_degree_single(
    telephony_data: pd.DataFrame,
    direction: Literal["all", "incoming", "outgoing"] = "all",
) -> Optional[int]:
    """Compute call degree for a single time window."""
    if telephony_data.empty:
        return None

    if "trace" not in telephony_data.columns:
        return None

    if direction == "all":
        return telephony_data["trace"].nunique()
    elif direction in ("incoming", "outgoing"):
        if "type" not in telephony_data.columns:
            return None
        filtered = telephony_data[telephony_data["type"] == direction]
        if filtered.empty:
            return 0
        return filtered["trace"].nunique()
    else:
        raise ValueError(
            f"Invalid direction: {direction}. Must be 'all', 'incoming', or 'outgoing'."
        )


def call_degree(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    direction: Literal["all", "incoming", "outgoing"] = "all",
) -> Union[Optional[int], Dict]:
    """
    Count unique contacts from phone calls.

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

    Returns
    -------
    int, None, or dict
        - If resolution is None: Number of unique contacts, or None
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

    if resolution is None:
        return _compute_call_degree_single(telephony_data, direction)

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
        value = _compute_call_degree_single(window_data, direction)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
