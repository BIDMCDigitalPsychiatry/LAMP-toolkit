"""Tests for time utilities."""

import datetime

import pytest

from lamp_toolkit.core.time_utils import (
    MS_IN_DAY,
    MS_IN_HOUR,
    now,
    ms_to_datetime,
    datetime_to_ms,
    ms_to_minutes,
    ms_to_hours,
    get_date_range_epochs,
    shift_time,
)


def test_constants():
    """Test time constants are correct."""
    assert MS_IN_HOUR == 3600000
    assert MS_IN_DAY == 86400000


def test_now():
    """Test now() returns reasonable timestamp."""
    ts = now()
    assert isinstance(ts, int)
    assert ts > 1700000000000  # After Nov 2023
    assert ts < 2000000000000  # Before year 2033


def test_ms_to_datetime():
    """Test millisecond to datetime conversion."""
    # Known timestamp: 2023-11-14 22:13:20 UTC
    ts = 1700000000000
    dt = ms_to_datetime(ts)
    assert isinstance(dt, datetime.datetime)
    assert dt.year == 2023
    assert dt.month == 11


def test_datetime_to_ms():
    """Test datetime to millisecond conversion."""
    dt = datetime.datetime(2023, 11, 14, 22, 13, 20)
    ts = datetime_to_ms(dt)
    assert isinstance(ts, int)


def test_roundtrip_conversion():
    """Test ms -> datetime -> ms roundtrip."""
    original = 1700000000000
    dt = ms_to_datetime(original)
    converted = datetime_to_ms(dt)
    # Allow 1 second difference due to precision
    assert abs(original - converted) < 1000


def test_ms_to_minutes():
    """Test milliseconds to minutes conversion."""
    assert ms_to_minutes(60000) == 1.0
    assert ms_to_minutes(120000) == 2.0
    assert ms_to_minutes(30000) == 0.5


def test_ms_to_hours():
    """Test milliseconds to hours conversion."""
    assert ms_to_hours(MS_IN_HOUR) == 1.0
    assert ms_to_hours(MS_IN_HOUR * 2) == 2.0


def test_get_date_range_epochs():
    """Test date range generation."""
    end_date = datetime.date(2024, 1, 15)
    start, end = get_date_range_epochs(days_back=7, end_date=end_date)

    assert isinstance(start, int)
    assert isinstance(end, int)
    assert start < end

    # Check it's approximately 7 days
    diff_days = (end - start) / MS_IN_DAY
    assert 6.9 < diff_days < 7.1


def test_get_date_range_epochs_no_align():
    """Test date range without 9am alignment."""
    end_date = datetime.date(2024, 1, 15)
    start, end = get_date_range_epochs(days_back=7, end_date=end_date, align_to_9am=False)

    assert isinstance(start, int)
    assert isinstance(end, int)


def test_shift_time():
    """Test time shifting to specific hour."""
    ts = 1700000000000  # Some timestamp
    shifted = shift_time(ts, hour=9)

    dt = ms_to_datetime(shifted)
    assert dt.hour == 9
    assert dt.minute == 0
    assert dt.second == 0
