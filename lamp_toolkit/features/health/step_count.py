"""
Step count calculation from steps data.

Extracts the total step count from HealthKit/Health Connect data.

Follows cortex logic:
- Filters to type == "step_count"
- Filters to sources containing "com." (HealthKit bundle IDs)
- Excludes Watch data (to avoid double-counting)
- Sums the filtered values
"""

from typing import Optional, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_steps


def _compute_step_count_single(
    steps_data: pd.DataFrame,
    data_type: str = "health",
) -> Optional[int]:
    """
    Compute step count for a single time window.

    Parameters
    ----------
    steps_data : pd.DataFrame
        Steps data with value, type, source, device_model columns
    data_type : str
        Source type: "health" (default), "pedometer", or "watch"

    Returns
    -------
    int or None
        Total step count, or None if no data
    """
    if steps_data.empty:
        return None

    if "value" not in steps_data.columns:
        return None

    df = steps_data.copy()

    # Filter to step_count type if column exists
    if "type" in df.columns:
        df = df[df["type"] == "step_count"]

    if df.empty:
        return None

    if data_type == "health":
        # Filter to HealthKit sources (bundle IDs starting with "com.")
        if "source" in df.columns:
            df = df[df["source"].astype(str).str.contains("com.", na=False)]

        # Exclude Watch data to avoid double-counting
        if "device_model" in df.columns:
            df = df[df["device_model"] != "Watch"]

        if df.empty:
            return None

        # Sum HealthKit step counts
        valid_values = df["value"].dropna()
        if valid_values.empty:
            return None
        return int(valid_values.sum())

    elif data_type == "pedometer":
        # Filter to pedometer sources
        if "source" in df.columns:
            df = df[df["source"].astype(str).str.contains("pedometer", na=False)]

        if df.empty:
            return None

        # Use max for pedometer (cumulative counts)
        valid_values = df["value"].dropna()
        if valid_values.empty:
            return None
        return int(valid_values.max())

    elif data_type == "watch":
        # Filter to Watch data only
        if "device_model" in df.columns:
            df = df[df["device_model"] == "Watch"]
        else:
            return None

        if df.empty:
            return None

        # Sum Watch step counts
        valid_values = df["value"].dropna()
        if valid_values.empty:
            return None
        return int(valid_values.sum())

    else:
        raise ValueError(f"data_type must be 'health', 'pedometer', or 'watch', got: {data_type}")


def step_count(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    data_type: str = "health",
) -> Union[Optional[int], Dict]:
    """
    Get total step count from steps data.

    Follows cortex logic for filtering and aggregation:
    - Filters to type == "step_count"
    - For health: filters to HealthKit sources (com.*), excludes Watch, sums values
    - For pedometer: filters to pedometer source, returns max (cumulative)
    - For watch: filters to Watch device_model, sums values

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches steps data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded steps data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
        If provided, returns windowed results matching cortex format.
        If None, returns single aggregate value.
    data_type : str, default="health"
        Source type for step data:
        - "health": HealthKit/Health Connect (default, excludes Watch)
        - "pedometer": Native pedometer (iOS CMPedometer)
        - "watch": Apple Watch steps only

    Returns
    -------
    int, None, or dict
        - If resolution is None: Total step count, or None
        - If resolution is provided: Dict with 'data' list of
          {'timestamp': ..., 'value': ...} for each window

    Examples
    --------
    >>> # Simple usage with participant ID
    >>> result = step_count(id='U123', start=START, end=END)
    >>> print(f"Total steps: {result}")

    >>> # With daily resolution (matches cortex)
    >>> from lamp_toolkit.core import MS_IN_DAY
    >>> result = step_count(id='U123', start=START, end=END, resolution=MS_IN_DAY)
    >>> for day in result['data']:
    ...     print(f"{day['timestamp']}: {day['value']} steps")
    """
    # Resolve data source
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        steps_data = fetch_steps(id, start, end)
    elif data is not None:
        steps_data = data
        if not steps_data.empty and 'timestamp' in steps_data.columns:
            if start is None:
                start = int(steps_data['timestamp'].min())
            if end is None:
                end = int(steps_data['timestamp'].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # Simple mode: no resolution, return single value
    if resolution is None:
        return _compute_step_count_single(steps_data, data_type=data_type)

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
        if steps_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (steps_data['timestamp'] >= window_start) & (steps_data['timestamp'] < window_end)
            window_data = steps_data[mask]

        value = _compute_step_count_single(window_data, data_type=data_type)
        results.append({'timestamp': window_start, 'value': value})

    return {
        'timestamp': start,
        'duration': end - start,
        'resolution': resolution,
        'data': results
    }
