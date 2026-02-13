"""
Accelerometer jerk calculation.

Jerk is the rate of change of acceleration with respect to time (m/s^3).
"""

from typing import Optional, Union, Dict

import numpy as np
import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_accelerometer


def _compute_acc_jerk_single(
    accelerometer_data: pd.DataFrame,
    threshold: int = 500,
) -> pd.DataFrame:
    """Compute jerk from accelerometer data for a single time window."""
    if accelerometer_data.empty:
        return pd.DataFrame(columns=["start", "end", "acc_jerk"])

    required_cols = {"timestamp", "x", "y", "z"}
    if not required_cols.issubset(accelerometer_data.columns):
        return pd.DataFrame(columns=["start", "end", "acc_jerk"])

    # Work with a copy to avoid modifying input
    acc_df = accelerometer_data[["x", "y", "z", "timestamp"]].copy()

    # Remove duplicate timestamps
    acc_df["timestamp_shift"] = acc_df["timestamp"].shift()
    acc_df = acc_df[acc_df["timestamp"] != acc_df["timestamp_shift"]]

    # Calculate time difference (in seconds, from previous point)
    # Use absolute value to handle both ascending and descending timestamp order
    acc_df["dt"] = (acc_df["timestamp"].shift() - acc_df["timestamp"]).abs() / 1000

    # Get shifted values for derivative calculation
    acc_df["x_shift"] = acc_df["x"].shift()
    acc_df["y_shift"] = acc_df["y"].shift()
    acc_df["z_shift"] = acc_df["z"].shift()

    # Filter by threshold (dt should be less than threshold/1000 seconds)
    acc_df = acc_df[acc_df["dt"] < (threshold / 1000)]

    if len(acc_df) == 0:
        return pd.DataFrame(columns=["start", "end", "acc_jerk"])

    # Calculate derivative of acceleration (jerk) for each axis
    x_jerk = (acc_df["x_shift"] - acc_df["x"]) / acc_df["dt"]
    y_jerk = (acc_df["y_shift"] - acc_df["y"]) / acc_df["dt"]
    z_jerk = (acc_df["z_shift"] - acc_df["z"]) / acc_df["dt"]

    # Calculate magnitude of jerk vector
    acc_df["acc_jerk"] = np.sqrt(x_jerk.pow(2) + y_jerk.pow(2) + z_jerk.pow(2))

    # Remove NaN values and prepare output
    acc_df = acc_df.dropna()
    acc_df = acc_df[["timestamp", "timestamp_shift", "acc_jerk"]]
    acc_df.columns = ["start", "end", "acc_jerk"]

    return acc_df.reset_index(drop=True)


def acc_jerk(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    threshold: int = 500,
) -> Union[pd.DataFrame, Dict]:
    """
    Calculate jerk from accelerometer data.

    Jerk is the rate at which acceleration changes with respect to time.
    Computed as the magnitude of the derivative of acceleration.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches accelerometer data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded accelerometer data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
        If provided, returns mean jerk per time window.
    threshold : int, optional
        Maximum time difference (in ms) between consecutive points
        to include in jerk calculation. Points with larger gaps
        are excluded as jerk becomes meaningless. Default is 500ms.

    Returns
    -------
    pd.DataFrame or dict
        If resolution is None: DataFrame with columns: start, end, acc_jerk.
        Each row represents jerk between two consecutive timestamps.

        If resolution is provided: Dict with 'data' list of
        {'timestamp': ..., 'value': mean_jerk} for each window.
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        acc_data = fetch_accelerometer(id, start, end)
    elif data is not None:
        acc_data = data
        if not acc_data.empty and 'timestamp' in acc_data.columns:
            if start is None:
                start = int(acc_data['timestamp'].min())
            if end is None:
                end = int(acc_data['timestamp'].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # No resolution: return raw jerk values
    if resolution is None:
        jerk_df = _compute_acc_jerk_single(acc_data, threshold)
        if id is not None:
            return {
                'timestamp': start,
                'duration': end - start,
                'data': jerk_df.to_dict('records') if not jerk_df.empty else []
            }
        return jerk_df

    # Resolution mode: return mean jerk per window
    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if acc_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (acc_data['timestamp'] >= window_start) & (acc_data['timestamp'] < window_end)
            window_data = acc_data[mask]

        jerk_df = _compute_acc_jerk_single(window_data, threshold)
        if jerk_df.empty:
            value = None
        else:
            value = float(jerk_df['acc_jerk'].mean())

        results.append({'timestamp': window_start, 'value': value})

    return {
        'timestamp': start,
        'duration': end - start,
        'resolution': resolution,
        'data': results
    }
