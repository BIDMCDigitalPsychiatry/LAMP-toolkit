"""
Call number (count) calculation from telephony data.

Counts the number of phone calls, with optional filtering by direction and source.
"""

from typing import Optional, Literal, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_telephony


def _compute_call_number_single(
    telephony_data: pd.DataFrame,
    direction: Literal["all", "incoming", "outgoing"] = "all",
) -> Optional[int]:
    """Compute call count for a single time window."""
    if telephony_data.empty:
        return None

    # Handle SensorKit aggregated data (has incoming_count, outgoing_count columns)
    if "incoming_count" in telephony_data.columns or "outgoing_count" in telephony_data.columns:
        if direction == "all":
            incoming = telephony_data.get("incoming_count", pd.Series([0])).sum()
            outgoing = telephony_data.get("outgoing_count", pd.Series([0])).sum()
            return int((incoming or 0) + (outgoing or 0))
        elif direction == "incoming":
            return int(telephony_data.get("incoming_count", pd.Series([0])).sum() or 0)
        elif direction == "outgoing":
            return int(telephony_data.get("outgoing_count", pd.Series([0])).sum() or 0)

    # Handle direct telephony data (has type column with individual events)
    if "type" not in telephony_data.columns:
        # If no type column, count all rows
        return len(telephony_data) if direction == "all" else None

    if direction == "all":
        return len(telephony_data)
    elif direction in ("incoming", "outgoing"):
        filtered = telephony_data[telephony_data["type"] == direction]
        return len(filtered)
    else:
        raise ValueError(f"Invalid direction: {direction}. Must be 'all', 'incoming', or 'outgoing'.")


def call_number(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    direction: Literal["all", "incoming", "outgoing"] = "all",
    source: Optional[Literal["all", "telephony", "sensorkit"]] = "all",
) -> Union[Optional[int], Dict]:
    """
    Count the number of phone calls.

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
        If provided, returns windowed results matching cortex format.
        If None, returns single aggregate value.
    direction : str, optional
        Which calls to count: "all", "incoming", or "outgoing".
        Default is "all".
    source : str, optional
        Data source to use: "all", "telephony" (direct logs), or "sensorkit" (aggregated).
        Default is "all".

    Returns
    -------
    int, None, or dict
        - If resolution is None: Call count, or None
        - If resolution is provided: Dict with 'data' list of
          {'timestamp': ..., 'value': ...} for each window

    Examples
    --------
    >>> # Simple usage with participant ID
    >>> result = call_number(id='U123', start=START, end=END)
    >>> print(f"Total calls: {result}")

    >>> # Filter by direction and source (matches cortex)
    >>> result = call_number(id='U123', start=START, end=END,
    ...                      direction='incoming', source='telephony')

    >>> # With daily resolution (matches cortex)
    >>> from lamp_toolkit.core import MS_IN_DAY
    >>> result = call_number(id='U123', start=START, end=END, resolution=MS_IN_DAY)
    >>> for day in result['data']:
    ...     print(f"{day['timestamp']}: {day['value']} calls")
    """
    # Resolve data source
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        telephony_data = fetch_telephony(id, start, end)
    elif data is not None:
        telephony_data = data
        if not telephony_data.empty and 'timestamp' in telephony_data.columns:
            if start is None:
                start = int(telephony_data['timestamp'].min())
            if end is None:
                end = int(telephony_data['timestamp'].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # Filter by source if specified
    if source != "all" and not telephony_data.empty and "source" in telephony_data.columns:
        telephony_data = telephony_data[telephony_data["source"] == source].copy()

    # Simple mode: no resolution, return single value
    if resolution is None:
        return _compute_call_number_single(telephony_data, direction)

    # Resolution mode: return windowed values
    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [
        (start + i * resolution, start + (i + 1) * resolution)
        for i in range(n_windows)
    ]

    results = []
    for window_start, window_end in windows:
        if telephony_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (telephony_data['timestamp'] >= window_start) & (telephony_data['timestamp'] < window_end)
            window_data = telephony_data[mask]

        value = _compute_call_number_single(window_data, direction)
        results.append({'timestamp': window_start, 'value': value})

    return {
        'timestamp': start,
        'duration': end - start,
        'resolution': resolution,
        'data': results
    }
