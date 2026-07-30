"""
Text degree (unique contacts) calculation from messages usage data.

Counts the number of unique contacts texted from aggregated message data.
"""

from typing import Dict, Optional, Union

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_messages


def _compute_text_degree_single(
    messages_data: pd.DataFrame,
) -> Optional[int]:
    """Compute text degree for a single time window."""
    if messages_data.empty:
        return None

    col = "totalUniqueContacts"
    if col not in messages_data.columns:
        return None

    return int(messages_data[col].sum())


def text_degree(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[int], Dict]:
    """
    Count unique contacts from text messages.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches messages data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded messages data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).

    Returns
    -------
    int, None, or dict
        - If resolution is None: Number of unique contacts, or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        messages_data = fetch_messages(id, start, end)
    elif data is not None:
        messages_data = data
        if not messages_data.empty and "timestamp" in messages_data.columns:
            if start is None:
                start = int(messages_data["timestamp"].min())
            if end is None:
                end = int(messages_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    if resolution is None:
        return _compute_text_degree_single(messages_data)

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if messages_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (messages_data["timestamp"] >= window_start) & (
                messages_data["timestamp"] < window_end
            )
            window_data = messages_data[mask]
        value = _compute_text_degree_single(window_data)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
