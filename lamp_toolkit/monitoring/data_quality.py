"""
Data quality monitoring for passive sensor data.

Calculates GPS and accelerometer data quality metrics, tracks days since
quality thresholds, and monitors activity completion.

Functions accept either:
- A participant ID (str) - fetches data from LAMP API
- A DataFrame - uses data directly
"""

import pandas as pd
from typing import Optional, Dict, Union

try:
    import LAMP
    LAMP_AVAILABLE = True
except ImportError:
    LAMP_AVAILABLE = False

from lamp_toolkit.core import now as now_epoch, MS_IN_DAY


def _resolve_gps_data(
    data: Union[str, pd.DataFrame],
    start_time: Optional[int] = None,
    end_time: Optional[int] = None
) -> pd.DataFrame:
    """
    Resolve GPS data from either participant ID or DataFrame.

    Parameters
    ----------
    data : str or pd.DataFrame
        Either a participant ID (str) or GPS DataFrame
    start_time : int or None
        Start time for LAMP query (epoch ms)
    end_time : int or None
        End time for LAMP query (epoch ms)

    Returns
    -------
    pd.DataFrame
        GPS sensor data
    """
    if isinstance(data, pd.DataFrame):
        return data

    if isinstance(data, str):
        if not LAMP_AVAILABLE:
            raise ImportError(
                "LAMP-core package is required when passing participant ID. "
                "Install with: pip install LAMP-core"
            )

        # Fetch all GPS events from LAMP API within time range
        # _limit=0 returns all events (no pagination limit)
        # Time range is bounded by start_time/end_time so data volume is controlled
        events = LAMP.SensorEvent.all_by_participant(
            data,
            origin='lamp.gps',
            _from=start_time,
            to=end_time,
            _limit=0
        )['data']

        if not events:
            return pd.DataFrame()

        # Convert to DataFrame
        rows = []
        for event in events:
            row = {'timestamp': event.get('timestamp')}
            if 'data' in event and isinstance(event['data'], dict):
                row.update(event['data'])
            rows.append(row)

        return pd.DataFrame(rows)

    raise TypeError(f"Expected str or DataFrame, got {type(data)}")


def calculate_gps_dq(
    data: Union[str, pd.DataFrame],
    start_time: Optional[int] = None,
    end_time: Optional[int] = None,
    bin_size_ms: int = 10000,
) -> Optional[float]:
    """
    Calculate GPS data quality using bin-based approach (matches cortex).

    Divides the time range into bins and calculates the proportion of bins
    that contain at least one GPS data point.

    Data quality = (bins with data) / (total bins)

    Parameters
    ----------
    data : str or pd.DataFrame
        Either a participant ID (str) to fetch from LAMP, or GPS DataFrame
    start_time : int or None, optional
        Start time (epoch ms). If None, uses min timestamp in data.
    end_time : int or None, optional
        End time (epoch ms). If None, uses max timestamp in data.
    bin_size_ms : int, default=10000
        Bin size in milliseconds (default 10 seconds, matching cortex)

    Returns
    -------
    float or None
        Data quality value (0-1), or None if unable to calculate

    Examples
    --------
    >>> # From participant ID
    >>> dq = calculate_gps_dq('U1234567890', start_time=start, end_time=end)

    >>> # From DataFrame
    >>> dq = calculate_gps_dq(gps_df, start_time=start, end_time=end)

    Notes
    -----
    This matches the cortex.secondary.data_quality calculation:
    - Time range is divided into bins of bin_size_ms (default 10 seconds)
    - Each bin is checked for presence of at least one GPS point
    - DQ = (number of bins with data) / (total number of bins)

    For a 24-hour period with 10-second bins: 8,640 total bins
    """
    gps_data = _resolve_gps_data(data, start_time, end_time)

    if gps_data.empty:
        return None

    if 'timestamp' not in gps_data.columns:
        return None

    # Determine time range
    if start_time is None:
        start_time = int(gps_data['timestamp'].min())
    if end_time is None:
        end_time = int(gps_data['timestamp'].max())

    # Filter to time range
    df = gps_data[
        (gps_data['timestamp'] >= start_time) &
        (gps_data['timestamp'] <= end_time)
    ]

    if df.empty:
        return None

    # Calculate total number of bins
    duration_ms = end_time - start_time
    total_bins = duration_ms // bin_size_ms

    if total_bins <= 0:
        return None

    # Assign each data point to a bin
    # Bin index = (timestamp - start_time) // bin_size_ms
    bin_indices = (df['timestamp'] - start_time) // bin_size_ms

    # Count unique bins that have at least one data point
    bins_with_data = bin_indices.nunique()

    # Data quality is ratio of bins with data to total bins (capped at 1.0)
    dq = min(1.0, bins_with_data / total_bins)

    return dq


def gps_dq(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    bin_size_ms: int = 10000,
) -> Union[Optional[float], Dict]:
    """
    Calculate GPS data quality using bin-based approach (matches cortex).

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
    bin_size_ms : int, default=10000
        Bin size in milliseconds (default 10 seconds, matching cortex)

    Returns
    -------
    float, None, or dict
        - If resolution is None: GPS DQ value (0-1), or None
        - If resolution is provided: Dict with 'data' list containing daily values

    Examples
    --------
    >>> # Single value for entire range
    >>> dq = gps_dq(id='U1234567890', start=START, end=END)

    >>> # Daily values
    >>> dq = gps_dq(id='U1234567890', start=START, end=END, resolution=MS_IN_DAY)
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        gps_data = _resolve_gps_data(id, start, end)
    elif data is not None:
        gps_data = data
        if not gps_data.empty and 'timestamp' in gps_data.columns:
            if start is None:
                start = int(gps_data['timestamp'].min())
            if end is None:
                end = int(gps_data['timestamp'].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    if resolution is None:
        return calculate_gps_dq(gps_data, start_time=start, end_time=end, bin_size_ms=bin_size_ms)

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if gps_data.empty:
            value = None
        else:
            value = calculate_gps_dq(gps_data, start_time=window_start, end_time=window_end, bin_size_ms=bin_size_ms)
        results.append({'timestamp': window_start, 'value': value})

    return {'timestamp': start, 'duration': end - start, 'resolution': resolution, 'data': results}


def calculate_gps_dq_past_24h(
    data: Union[str, pd.DataFrame],
    bin_size_ms: int = 10000,
) -> Optional[float]:
    """
    Calculate GPS data quality for the past 24 hours.

    Uses bin-based calculation matching cortex: divides 24 hours into
    10-second bins (8,640 bins) and counts proportion with GPS data.

    Parameters
    ----------
    data : str or pd.DataFrame
        Either a participant ID (str) to fetch from LAMP, or GPS DataFrame
    bin_size_ms : int, default=10000
        Bin size in milliseconds (default 10 seconds)

    Returns
    -------
    float or None
        GPS data quality value (0-1), or None if unable to calculate

    Examples
    --------
    >>> # From participant ID
    >>> dq = calculate_gps_dq_past_24h('U1234567890')

    >>> # From DataFrame
    >>> dq = calculate_gps_dq_past_24h(gps_df)
    """
    end_time = now_epoch()
    start_time = end_time - MS_IN_DAY

    return calculate_gps_dq(
        data,
        start_time=start_time,
        end_time=end_time,
        bin_size_ms=bin_size_ms,
    )


def calculate_days_since_dq_threshold(
    data: Union[str, pd.DataFrame],
    threshold: float = 0.5,
    lookback_days: int = 7,
    bin_size_ms: int = 10000,
) -> Union[int, str]:
    """
    Calculate days since GPS data quality exceeded threshold.

    Parameters
    ----------
    data : str or pd.DataFrame
        Either a participant ID (str) to fetch from LAMP, or GPS DataFrame
    threshold : float, default=0.5
        Data quality threshold (0-1)
    lookback_days : int, default=7
        Number of days to look back
    bin_size_ms : int, default=10000
        Bin size in milliseconds for DQ calculation

    Returns
    -------
    int or str
        Days since threshold exceeded, 'NA' if never exceeded, or '6+' if
        threshold not exceeded in lookback period

    Examples
    --------
    >>> # From participant ID
    >>> days = calculate_days_since_dq_threshold('U1234567890')

    >>> # From DataFrame
    >>> days = calculate_days_since_dq_threshold(gps_df, threshold=0.5)
    """
    end_time = now_epoch()
    start_time = end_time - (lookback_days * MS_IN_DAY)

    # Resolve data (fetch from LAMP if needed)
    gps_data = _resolve_gps_data(data, start_time, end_time)

    if gps_data.empty:
        return 'NA'

    # Check each day going backwards
    for days_ago in range(lookback_days):
        day_end = end_time - (days_ago * MS_IN_DAY)
        day_start = day_end - MS_IN_DAY

        dq = calculate_gps_dq(
            gps_data,
            start_time=day_start,
            end_time=day_end,
            bin_size_ms=bin_size_ms,
        )

        if dq is not None and dq > threshold:
            return days_ago

    return f'{lookback_days - 1}+'


def calculate_accelerometer_dq(
    accelerometer_data: pd.DataFrame,
    start_time: Optional[int] = None,
    end_time: Optional[int] = None,
    expected_frequency_hz: float = 5.0
) -> Optional[float]:
    """
    Calculate accelerometer data quality.

    Parameters
    ----------
    accelerometer_data : pd.DataFrame
        Accelerometer sensor data with timestamp column
    start_time : int or None, optional
        Start time (epoch ms)
    end_time : int or None, optional
        End time (epoch ms)
    expected_frequency_hz : float, default=5.0
        Expected sampling frequency (typically 5Hz for accelerometer)

    Returns
    -------
    float or None
        Data quality value (0-1)
    """
    if accelerometer_data.empty:
        return None

    if 'timestamp' not in accelerometer_data.columns:
        return None

    # Determine time range
    if start_time is None:
        start_time = accelerometer_data['timestamp'].min()
    if end_time is None:
        end_time = accelerometer_data['timestamp'].max()

    # Filter to time range
    df = accelerometer_data[
        (accelerometer_data['timestamp'] >= start_time) &
        (accelerometer_data['timestamp'] <= end_time)
    ]

    if df.empty:
        return None

    # Calculate expected number of samples
    duration_ms = end_time - start_time
    expected_samples = (duration_ms / 1000) * expected_frequency_hz

    if expected_samples <= 0:
        return None

    # Calculate actual samples
    actual_samples = len(df)

    # Data quality is ratio (capped at 1.0)
    dq = min(1.0, actual_samples / expected_samples)

    return dq


def get_sensor_availability(
    sensor_data: Dict[str, pd.DataFrame]
) -> Dict[str, bool]:
    """
    Check which sensors have data.

    Parameters
    ----------
    sensor_data : dict
        Dictionary mapping sensor name to DataFrame

    Returns
    -------
    dict
        Dictionary mapping sensor name -> has_data (bool)
    """
    availability = {}

    for sensor_name, df in sensor_data.items():
        if df is None:
            availability[sensor_name] = False
        elif isinstance(df, pd.DataFrame):
            availability[sensor_name] = not df.empty
        else:
            availability[sensor_name] = False

    return availability


def generate_dq_summary(
    gps_data: pd.DataFrame,
    accelerometer_data: Optional[pd.DataFrame] = None,
    activity_events: Optional[pd.DataFrame] = None,
    lookback_days: int = 7
) -> Dict:
    """
    Generate comprehensive data quality summary.

    Parameters
    ----------
    gps_data : pd.DataFrame
        GPS sensor data
    accelerometer_data : pd.DataFrame or None, optional
        Accelerometer sensor data
    activity_events : pd.DataFrame or None, optional
        Activity events
    lookback_days : int, default=7
        Days to look back for DQ threshold calculation

    Returns
    -------
    dict
        Data quality summary
    """
    summary = {
        'gps_dq_past_24h': None,
        'days_since_gps_dq_threshold': None,
        'accelerometer_dq_past_24h': None,
        'days_since_last_activity': None,
        'has_gps_data': False,
        'has_accelerometer_data': False,
        'has_activity_data': False
    }

    # GPS DQ
    if gps_data is not None and not gps_data.empty:
        summary['has_gps_data'] = True
        summary['gps_dq_past_24h'] = calculate_gps_dq_past_24h(gps_data)
        summary['days_since_gps_dq_threshold'] = calculate_days_since_dq_threshold(
            gps_data, lookback_days=lookback_days
        )

    # Accelerometer DQ
    if accelerometer_data is not None and not accelerometer_data.empty:
        summary['has_accelerometer_data'] = True
        end_time = now_epoch()
        start_time = end_time - MS_IN_DAY
        summary['accelerometer_dq_past_24h'] = calculate_accelerometer_dq(
            accelerometer_data,
            start_time=start_time,
            end_time=end_time
        )

    # Activity events
    if activity_events is not None and not activity_events.empty:
        summary['has_activity_data'] = True
        if 'timestamp' in activity_events.columns:
            last_activity = activity_events['timestamp'].max()
            days_since = (now_epoch() - last_activity) // MS_IN_DAY
            summary['days_since_last_activity'] = int(days_since)

    return summary
