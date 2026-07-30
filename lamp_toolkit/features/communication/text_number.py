"""
Text message number (count) calculation from messages data.

Counts the number of text messages, with optional filtering by direction and source.
"""

from typing import Optional, Literal, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_messages


def _compute_text_number_single(
    messages_data: pd.DataFrame,
    direction: Literal["all", "incoming", "outgoing"] = "all",
) -> Optional[int]:
    """Compute text message count for a single time window."""
    if messages_data.empty:
        return None

    # Check for SensorKit columns (incoming_count, outgoing_count from normalized fetch)
    if "incoming_count" in messages_data.columns or "outgoing_count" in messages_data.columns:
        if direction == "all":
            incoming = messages_data.get("incoming_count", pd.Series([0])).sum()
            outgoing = messages_data.get("outgoing_count", pd.Series([0])).sum()
            return int((incoming or 0) + (outgoing or 0))
        elif direction == "incoming":
            return int(messages_data.get("incoming_count", pd.Series([0])).sum() or 0)
        elif direction == "outgoing":
            return int(messages_data.get("outgoing_count", pd.Series([0])).sum() or 0)

    # Check for original SensorKit column names
    if (
        "totalIncomingMessages" in messages_data.columns
        or "totalOutgoingMessages" in messages_data.columns
    ):
        if direction == "all":
            incoming = messages_data.get("totalIncomingMessages", pd.Series([0])).sum()
            outgoing = messages_data.get("totalOutgoingMessages", pd.Series([0])).sum()
            return int((incoming or 0) + (outgoing or 0))
        elif direction == "incoming":
            return int(messages_data.get("totalIncomingMessages", pd.Series([0])).sum() or 0)
        elif direction == "outgoing":
            return int(messages_data.get("totalOutgoingMessages", pd.Series([0])).sum() or 0)

    # Direct SMS has 'type' column with individual events
    if "type" in messages_data.columns:
        if direction == "all":
            return len(messages_data)
        elif direction in ("incoming", "outgoing"):
            filtered = messages_data[messages_data["type"] == direction]
            return len(filtered)

    # Fallback: count rows if direction is all
    if direction == "all":
        return len(messages_data)

    return None


def text_number(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    direction: Literal["all", "incoming", "outgoing"] = "all",
    source: Optional[Literal["all", "sms", "sensorkit"]] = "all",
) -> Union[Optional[int], Dict]:
    """
    Count the number of text messages.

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
    direction : str, optional
        Which messages to count: "all", "incoming", or "outgoing".
        Default is "all".
    source : str, optional
        Data source to use: "all", "sms" (direct logs), or "sensorkit" (aggregated).
        Default is "all".

    Returns
    -------
    int, None, or dict
        - If resolution is None: Number of messages, or None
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

    # Filter by source if specified
    if source != "all" and not messages_data.empty and "source" in messages_data.columns:
        messages_data = messages_data[messages_data["source"] == source].copy()

    if resolution is None:
        return _compute_text_number_single(messages_data, direction)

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
        value = _compute_text_number_single(window_data, direction)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
