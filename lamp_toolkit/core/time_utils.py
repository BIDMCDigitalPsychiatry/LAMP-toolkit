"""
Time and date utilities for LAMP-toolkit.
"""

import datetime
import time
from typing import Optional, Tuple

# Constants
MS_IN_SECOND = 1000
MS_IN_MINUTE = 60 * MS_IN_SECOND
MS_IN_HOUR = 60 * MS_IN_MINUTE
MS_IN_DAY = 24 * MS_IN_HOUR


def now() -> int:
    """
    Get the current time as milliseconds since epoch.

    Returns
    -------
    int
        Current timestamp in milliseconds.

    Examples
    --------
    >>> current_time = now()
    """
    return int(time.time() * 1000)


def ms_to_datetime(timestamp_ms: int) -> datetime.datetime:
    """
    Convert milliseconds since epoch to datetime.

    Parameters
    ----------
    timestamp_ms : int
        Timestamp in milliseconds since epoch.

    Returns
    -------
    datetime.datetime
        Datetime object.

    Examples
    --------
    >>> dt = ms_to_datetime(1700000000000)
    """
    return datetime.datetime.fromtimestamp(timestamp_ms / 1000)


def datetime_to_ms(dt: datetime.datetime) -> int:
    """
    Convert datetime to milliseconds since epoch.

    Parameters
    ----------
    dt : datetime.datetime
        Datetime object.

    Returns
    -------
    int
        Timestamp in milliseconds since epoch.

    Examples
    --------
    >>> ts = datetime_to_ms(datetime.datetime(2024, 1, 1))
    """
    return int(dt.timestamp() * 1000)


def ms_to_minutes(ms: float) -> float:
    """
    Convert milliseconds to minutes.

    Parameters
    ----------
    ms : float
        Time in milliseconds.

    Returns
    -------
    float
        Time in minutes.
    """
    return ms / MS_IN_MINUTE


def ms_to_hours(ms: float) -> float:
    """
    Convert milliseconds to hours.

    Parameters
    ----------
    ms : float
        Time in milliseconds.

    Returns
    -------
    float
        Time in hours.
    """
    return ms / MS_IN_HOUR


def get_date_range_epochs(
    days_back: int = 30,
    end_date: Optional[datetime.date] = None,
    align_to_9am: bool = True,
) -> Tuple[int, int]:
    """
    Get start and end timestamps for a date range.

    Parameters
    ----------
    days_back : int, default=30
        Number of days to go back from end_date.
    end_date : datetime.date or None, default=None
        End date. If None, uses today.
    align_to_9am : bool, default=True
        If True, aligns timestamps to 9am (matching cortex behavior).

    Returns
    -------
    tuple of int
        (start_ms, end_ms) timestamps in milliseconds.

    Examples
    --------
    >>> start, end = get_date_range_epochs(days_back=7)
    >>> start, end = get_date_range_epochs(days_back=30, end_date=datetime.date(2024, 1, 1))
    """
    if end_date is None:
        end_date = datetime.date.today()

    start_date = end_date - datetime.timedelta(days=days_back)

    if align_to_9am:
        start_time = datetime.time(9, 0, 0)
        end_time = datetime.time(9, 0, 0)
    else:
        start_time = datetime.time(0, 0, 0)
        end_time = datetime.time(23, 59, 59)

    start_dt = datetime.datetime.combine(start_date, start_time)
    end_dt = datetime.datetime.combine(end_date, end_time)

    return datetime_to_ms(start_dt), datetime_to_ms(end_dt)


def shift_time(timestamp_ms: int, hour: int = 9) -> int:
    """
    Shift a timestamp to a specific hour of the same day.

    Parameters
    ----------
    timestamp_ms : int
        Original timestamp in milliseconds.
    hour : int, default=9
        Hour to shift to (0-23).

    Returns
    -------
    int
        Shifted timestamp in milliseconds.

    Examples
    --------
    >>> shifted = shift_time(1700000000000, hour=9)
    """
    dt = ms_to_datetime(timestamp_ms)
    shifted_dt = datetime.datetime.combine(dt.date(), datetime.time(hour, 0, 0))
    return datetime_to_ms(shifted_dt)
