"""
Heart rate aggregate features from HealthKit/wearable data.

Computes daily heart rate statistics including mean, min, max,
resting heart rate, and approximated HRV.
"""

from typing import Optional, Union, Dict, Literal
import numpy as np
import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_heart_rate as _fetch_heart_rate


FeatureType = Literal["mean", "min", "max", "std", "median", "resting", "hrv_rmssd"]


def _calculate_rmssd(hr_values: np.ndarray) -> float:
    """
    Calculate RMSSD from heart rate values by estimating R-R intervals.

    Note: This is an approximation. True HRV requires raw R-R interval data.
    For accurate HRV, use lamp.heartratevariability_sdnn data instead.

    Parameters
    ----------
    hr_values : np.ndarray
        Array of heart rate values in BPM

    Returns
    -------
    float
        RMSSD value in milliseconds, or NaN if insufficient data
    """
    if len(hr_values) < 2:
        return np.nan

    # Convert HR (bpm) to estimated R-R intervals (ms)
    # RR interval = 60000ms / HR
    rr_intervals = 60000 / hr_values

    # Calculate successive differences
    successive_diffs = np.diff(rr_intervals)

    # RMSSD = root mean square of successive differences
    return float(np.sqrt(np.mean(successive_diffs**2)))


def _compute_heart_rate_single(
    hr_data: pd.DataFrame,
    feature: str,
) -> Optional[float]:
    """Compute a single heart rate feature for one time window."""
    if hr_data.empty or "value" not in hr_data.columns:
        return None

    values = hr_data["value"].dropna().values
    if len(values) == 0:
        return None

    if feature == "mean":
        return float(np.mean(values))
    elif feature == "min":
        return float(np.min(values))
    elif feature == "max":
        return float(np.max(values))
    elif feature == "std":
        return float(np.std(values))
    elif feature == "median":
        return float(np.median(values))
    elif feature == "resting":
        return float(np.percentile(values, 5))
    elif feature == "hrv_rmssd":
        return _calculate_rmssd(values)
    else:
        raise ValueError(f"Unknown feature: {feature}")


def heart_rate(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    feature: FeatureType = "mean",
) -> Union[Optional[float], Dict]:
    """
    Calculate heart rate aggregate features.

    Computes various heart rate statistics from HealthKit/wearable data.
    Supports both single-value and windowed (resolution) modes.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches heart rate data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded heart rate data with 'timestamp' and 'value' columns.
        Use this OR id, not both.
    start : int, optional
        Start timestamp (ms). Required when using id or resolution.
    end : int, optional
        End timestamp (ms). Required when using id or resolution.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
        If provided, returns windowed results.
    feature : str, default='mean'
        Which aggregate to compute:
        - 'mean': Average heart rate (BPM)
        - 'min': Minimum heart rate (BPM)
        - 'max': Maximum heart rate (BPM)
        - 'std': Standard deviation (BPM)
        - 'median': Median heart rate (BPM)
        - 'resting': Resting heart rate estimate (5th percentile, BPM)
        - 'hrv_rmssd': Approximated HRV using RMSSD method (ms)

    Returns
    -------
    float, None, or dict
        - If resolution is None: Single aggregate value, or None if no data
        - If resolution is provided: Dict with structure:
          {
              'timestamp': start,
              'duration': end - start,
              'resolution': resolution,
              'data': [{'timestamp': window_start, 'value': computed_value}, ...]
          }

    Examples
    --------
    >>> # Single aggregate for entire period
    >>> result = heart_rate(id='U123', start=s, end=e, feature='mean')
    72.5

    >>> # Daily aggregates
    >>> from lamp_toolkit.core import MS_IN_DAY
    >>> result = heart_rate(id='U123', start=s, end=e, resolution=MS_IN_DAY)
    {'timestamp': s, 'duration': ..., 'resolution': 86400000, 'data': [...]}

    >>> # With pre-loaded data
    >>> result = heart_rate(data=my_hr_df, feature='resting')
    55.2

    Notes
    -----
    The 'hrv_rmssd' feature is an approximation based on converting HR readings
    to estimated R-R intervals. For accurate HRV measurements, use raw HRV data
    from `lamp.heartratevariability_sdnn` instead.

    Research Citations
    ------------------
    - Task Force of ESC/NASPE (1996). "Heart rate variability: standards of
      measurement." Circulation. DOI:10.1161/01.CIR.93.5.1043
    - Shaffer & Ginsberg (2017). "An Overview of Heart Rate Variability Metrics."
      Frontiers in Public Health. DOI:10.3389/fpubh.2017.00258
    """
    valid_features = ["mean", "min", "max", "std", "median", "resting", "hrv_rmssd"]
    if feature not in valid_features:
        raise ValueError(f"Invalid feature '{feature}'. Must be one of: {valid_features}")

    # Fetch or validate data
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        hr_data = _fetch_heart_rate(id, start, end)
    elif data is not None:
        hr_data = data.copy()
        if not hr_data.empty and "timestamp" in hr_data.columns:
            if start is None:
                start = int(hr_data["timestamp"].min())
            if end is None:
                end = int(hr_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # Single aggregate (no resolution)
    if resolution is None:
        return _compute_heart_rate_single(hr_data, feature)

    # Windowed aggregates
    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if hr_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (hr_data["timestamp"] >= window_start) & (hr_data["timestamp"] < window_end)
            window_data = hr_data[mask]

        value = _compute_heart_rate_single(window_data, feature)
        results.append({"timestamp": window_start, "value": value})

    return {
        "timestamp": start,
        "duration": end - start,
        "resolution": resolution,
        "data": results,
    }


# Convenience functions for specific features
def mean_hr(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[float], Dict]:
    """
    Calculate mean heart rate.

    See heart_rate() for full documentation.
    """
    return heart_rate(id=id, data=data, start=start, end=end, resolution=resolution, feature="mean")


def resting_hr(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[float], Dict]:
    """
    Calculate resting heart rate (5th percentile estimate).

    See heart_rate() for full documentation.
    """
    return heart_rate(
        id=id, data=data, start=start, end=end, resolution=resolution, feature="resting"
    )


def hrv_rmssd(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[float], Dict]:
    """
    Calculate approximated HRV using RMSSD method.

    Note: This is an approximation based on converting HR readings to estimated
    R-R intervals. For accurate HRV measurements, use raw HRV data from
    `lamp.heartratevariability_sdnn` instead.

    See heart_rate() for full documentation.
    """
    return heart_rate(
        id=id, data=data, start=start, end=end, resolution=resolution, feature="hrv_rmssd"
    )
