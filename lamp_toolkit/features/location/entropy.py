"""
Location entropy calculation from GPS data.

Calculates Shannon entropy of location distribution, measuring
mobility diversity. Higher entropy = more varied location patterns.
"""

import math
from typing import Optional, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_gps
from lamp_toolkit.features.location.significant_locations import _compute_significant_locations_single


def _compute_entropy_single(gps_data: pd.DataFrame, **sig_loc_kwargs) -> Optional[float]:
    """Compute entropy for a single time window."""
    if gps_data.empty:
        return None

    sig_locs = _compute_significant_locations_single(gps_data, **sig_loc_kwargs)

    if sig_locs.empty:
        return None

    # Calculate Shannon entropy: -sum(p * log(p))
    entropy_value = 0.0

    for _, row in sig_locs.iterrows():
        p = row["proportion"]
        if 0 < p <= 1:
            entropy_value -= p * math.log(p)

    return entropy_value


def entropy(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    **sig_loc_kwargs,
) -> Union[Optional[float], Dict]:
    """
    Calculate location entropy (Shannon entropy of location distribution).

    Entropy measures the diversity of locations visited. Higher entropy
    indicates more varied mobility patterns; zero entropy means all time
    was spent at a single location.

    Formula: H = -sum(p_i * ln(p_i)) for each location i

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
    float, None, or dict
        - If resolution is None: Entropy value (nats), or None
        - If resolution is provided: Dict with 'data' list of
          {'timestamp': ..., 'value': ...} for each window

    Examples
    --------
    >>> # Simple usage with participant ID
    >>> result = entropy(id='U123', start=START, end=END)
    >>> print(f"Entropy: {result}")

    >>> # With daily resolution (matches cortex)
    >>> from lamp_toolkit.core import MS_IN_DAY
    >>> result = entropy(id='U123', start=START, end=END, resolution=MS_IN_DAY)
    >>> for day in result['data']:
    ...     print(f"{day['timestamp']}: {day['value']}")
    """
    # Resolve data source
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        gps_data = fetch_gps(id, start, end)
    elif data is not None:
        gps_data = data
        if not gps_data.empty and 'timestamp' in gps_data.columns:
            if start is None:
                start = int(gps_data['timestamp'].min())
            if end is None:
                end = int(gps_data['timestamp'].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # Simple mode: no resolution, return single value
    if resolution is None:
        return _compute_entropy_single(gps_data, **sig_loc_kwargs)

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
        if gps_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (gps_data['timestamp'] >= window_start) & (gps_data['timestamp'] < window_end)
            window_data = gps_data[mask]

        value = _compute_entropy_single(window_data, **sig_loc_kwargs)
        results.append({'timestamp': window_start, 'value': value})

    return {
        'timestamp': start,
        'duration': end - start,
        'resolution': resolution,
        'data': results
    }
