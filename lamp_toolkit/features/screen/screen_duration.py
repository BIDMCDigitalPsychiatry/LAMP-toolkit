"""
Screen duration calculation from device_state data.

Calculates total time the screen was active (on and in use).
"""

from typing import Optional, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_device_state
from lamp_toolkit.features.screen.screen_active import screen_active


def _compute_screen_duration_single(device_state_data: pd.DataFrame, **screen_active_kwargs) -> Optional[int]:
    """Compute screen duration for a single time window."""
    if device_state_data.empty:
        return None

    bouts = screen_active(data=device_state_data, **screen_active_kwargs)

    if bouts.empty:
        return 0

    return int(bouts["duration_ms"].sum())


def screen_duration(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    **screen_active_kwargs,
) -> Union[Optional[int], Dict]:
    """
    Calculate total screen-on duration.

    Sums the duration of all screen active bouts detected by screen_active().

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches device state data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded device state data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
        If provided, returns windowed results matching cortex format.
        If None, returns single aggregate value.
    **screen_active_kwargs
        Additional arguments passed to screen_active().

    Returns
    -------
    int, None, or dict
        - If resolution is None: Total screen duration (ms), or None
        - If resolution is provided: Dict with 'data' list of
          {'timestamp': ..., 'value': ...} for each window

    Examples
    --------
    >>> # Simple usage with participant ID
    >>> result = screen_duration(id='U123', start=START, end=END)
    >>> print(f"Screen time: {result} ms")

    >>> # With daily resolution (matches cortex)
    >>> from lamp_toolkit.core import MS_IN_DAY
    >>> result = screen_duration(id='U123', start=START, end=END, resolution=MS_IN_DAY)
    >>> for day in result['data']:
    ...     print(f"{day['timestamp']}: {day['value']} ms")
    """
    # Resolve data source
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        device_data = fetch_device_state(id, start, end)
    elif data is not None:
        device_data = data
        if not device_data.empty and 'timestamp' in device_data.columns:
            if start is None:
                start = int(device_data['timestamp'].min())
            if end is None:
                end = int(device_data['timestamp'].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # Simple mode: no resolution, return single value
    if resolution is None:
        return _compute_screen_duration_single(device_data, **screen_active_kwargs)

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
        if device_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (device_data['timestamp'] >= window_start) & (device_data['timestamp'] < window_end)
            window_data = device_data[mask]

        value = _compute_screen_duration_single(window_data, **screen_active_kwargs)
        results.append({'timestamp': window_start, 'value': value})

    return {
        'timestamp': start,
        'duration': end - start,
        'resolution': resolution,
        'data': results
    }
