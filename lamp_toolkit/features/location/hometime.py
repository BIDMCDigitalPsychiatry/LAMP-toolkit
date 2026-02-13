"""
Hometime calculation from GPS data.

Calculates time spent at the most-visited location (typically home),
defined as the rank-0 significant location.
"""

from typing import Optional, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_gps
from lamp_toolkit.features.location.significant_locations import _compute_significant_locations_single


def _compute_hometime_single(gps_data: pd.DataFrame, **sig_loc_kwargs) -> Optional[int]:
    """Compute hometime for a single time window."""
    if gps_data.empty:
        return None

    sig_locs = _compute_significant_locations_single(gps_data, **sig_loc_kwargs)

    if sig_locs.empty:
        return None

    home = sig_locs[sig_locs["rank"] == 0]

    if home.empty:
        return None

    return int(home.iloc[0]["duration_ms"])


def hometime(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    **sig_loc_kwargs,
) -> Union[Optional[int], Dict]:
    """
    Calculate time spent at the most-visited location.

    The "home" location is defined as the significant location where
    the participant spends the most time (rank 0).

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
        If provided, returns windowed results matching cortex format.
        If None, returns single aggregate value.
    **sig_loc_kwargs
        Additional arguments passed to significant_locations().

    Returns
    -------
    int, None, or dict
        - If resolution is None: Time spent at home (ms), or None
        - If resolution is provided: Dict with 'data' list of
          {'timestamp': ..., 'value': ...} for each window

    Examples
    --------
    >>> # Simple usage with participant ID
    >>> from lamp_toolkit.core import MS_IN_DAY
    >>> result = hometime(id='U123', start=START, end=END)
    >>> print(f"Hometime: {result} ms")

    >>> # With daily resolution (matches cortex)
    >>> result = hometime(id='U123', start=START, end=END, resolution=MS_IN_DAY)
    >>> for day in result['data']:
    ...     print(f"{day['timestamp']}: {day['value']} ms")

    >>> # With pre-loaded data (for testing or efficiency)
    >>> result = hometime(data=gps_df)
    """
    # Resolve data source
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        gps_data = fetch_gps(id, start, end)
    elif data is not None:
        gps_data = data
        # Infer start/end from data if not provided
        if not gps_data.empty and 'timestamp' in gps_data.columns:
            if start is None:
                start = int(gps_data['timestamp'].min())
            if end is None:
                end = int(gps_data['timestamp'].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # Simple mode: no resolution, return single value
    if resolution is None:
        return _compute_hometime_single(gps_data, **sig_loc_kwargs)

    # Resolution mode: return windowed values (cortex-compatible format)
    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [
        (start + i * resolution, start + (i + 1) * resolution)
        for i in range(n_windows)
    ]

    results = []
    for window_start, window_end in windows:
        # Filter data to this window
        if gps_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (gps_data['timestamp'] >= window_start) & (gps_data['timestamp'] < window_end)
            window_data = gps_data[mask]

        value = _compute_hometime_single(window_data, **sig_loc_kwargs)
        results.append({'timestamp': window_start, 'value': value})

    return {
        'timestamp': start,
        'duration': end - start,
        'resolution': resolution,
        'data': results
    }
