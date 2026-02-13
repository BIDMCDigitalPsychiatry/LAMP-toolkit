"""
Health and motion test fixtures with known expected values.

These fixtures provide steps, sleep, device_state, and accelerometer data
with manually calculated expected outcomes for testing.

Steps Data Schema:
    - timestamp: Event timestamp (ms)
    - value: Cumulative step count at that moment

Sleep Data Schema:
    - timestamp: Event timestamp (ms)
    - representation: "in_bed", "in_sleep", or "in_awake"
    - duration: Duration in milliseconds

Device State Data Schema:
    - timestamp: Event timestamp (ms)
    - battery_level: Battery percentage (0-100)

Accelerometer Data Schema:
    - timestamp: Event timestamp (ms)
    - x, y, z: Acceleration components (m/s^2)
"""

from typing import List, Dict, Any
import math

import pandas as pd

# Constants
MS_IN_SECOND = 1000
MS_IN_MINUTE = 60 * MS_IN_SECOND
MS_IN_HOUR = 60 * MS_IN_MINUTE

# Base timestamp: midnight on a test day
BASE_TIMESTAMP = 1700006400000  # 2023-11-15 00:00:00 UTC


def create_typical_day_steps() -> pd.DataFrame:
    """
    Create step count data for a typical day.

    Step counts are cumulative throughout the day:
    - 8:00 AM: 100 steps (morning routine)
    - 9:00 AM: 500 steps (commute)
    - 12:00 PM: 2000 steps (morning activity)
    - 3:00 PM: 4500 steps (afternoon walks)
    - 6:00 PM: 7000 steps (evening)
    - 9:00 PM: 8500 steps (final count)

    Expected total: 8500 steps (last value since cumulative)
    """
    steps = [
        {"timestamp": BASE_TIMESTAMP + 8 * MS_IN_HOUR, "value": 100},
        {"timestamp": BASE_TIMESTAMP + 9 * MS_IN_HOUR, "value": 500},
        {"timestamp": BASE_TIMESTAMP + 12 * MS_IN_HOUR, "value": 2000},
        {"timestamp": BASE_TIMESTAMP + 15 * MS_IN_HOUR, "value": 4500},
        {"timestamp": BASE_TIMESTAMP + 18 * MS_IN_HOUR, "value": 7000},
        {"timestamp": BASE_TIMESTAMP + 21 * MS_IN_HOUR, "value": 8500},
    ]
    return pd.DataFrame(steps)


def create_no_steps() -> pd.DataFrame:
    """Create empty steps data."""
    return pd.DataFrame(columns=["timestamp", "value"])


def create_typical_night_sleep() -> pd.DataFrame:
    """
    Create sleep data for a typical night.

    Sleep periods:
    1. In bed from 10:00 PM to 6:00 AM = 8 hours = 28,800,000 ms
    2. Actual sleep from 10:30 PM to 5:30 AM = 7 hours = 25,200,000 ms
    3. Brief awake period: 2:00 AM to 2:15 AM = 15 minutes = 900,000 ms
    """
    sleep = [
        {
            "timestamp": BASE_TIMESTAMP + 22 * MS_IN_HOUR,  # 10:00 PM
            "representation": "in_bed",
            "duration": 8 * MS_IN_HOUR,  # 28,800,000 ms
        },
        {
            "timestamp": BASE_TIMESTAMP + 22 * MS_IN_HOUR + 30 * MS_IN_MINUTE,  # 10:30 PM
            "representation": "in_sleep",
            "duration": 7 * MS_IN_HOUR,  # 25,200,000 ms
        },
        {
            "timestamp": BASE_TIMESTAMP + 26 * MS_IN_HOUR,  # 2:00 AM next day
            "representation": "in_awake",
            "duration": 15 * MS_IN_MINUTE,  # 900,000 ms
        },
    ]
    return pd.DataFrame(sleep)


def create_no_sleep() -> pd.DataFrame:
    """Create empty sleep data."""
    return pd.DataFrame(columns=["timestamp", "representation", "duration"])


def create_typical_day_battery() -> pd.DataFrame:
    """
    Create device state data with battery levels for a typical day.

    Battery readings:
    - 8:00 AM: 100% (fully charged)
    - 12:00 PM: 80%
    - 4:00 PM: 55%
    - 8:00 PM: 30%

    Expected mean: (100 + 80 + 55 + 30) / 4 = 66.25
    """
    states = [
        {"timestamp": BASE_TIMESTAMP + 8 * MS_IN_HOUR, "battery_level": 100},
        {"timestamp": BASE_TIMESTAMP + 12 * MS_IN_HOUR, "battery_level": 80},
        {"timestamp": BASE_TIMESTAMP + 16 * MS_IN_HOUR, "battery_level": 55},
        {"timestamp": BASE_TIMESTAMP + 20 * MS_IN_HOUR, "battery_level": 30},
    ]
    return pd.DataFrame(states)


def create_no_battery() -> pd.DataFrame:
    """Create empty device state data."""
    return pd.DataFrame(columns=["timestamp", "battery_level"])


def create_simple_accelerometer() -> pd.DataFrame:
    """
    Create simple accelerometer data with known jerk values.

    Accelerometer readings at 200ms intervals (5 Hz):
    - t=0:     x=0, y=0, z=9.8 (rest, gravity only)
    - t=200:   x=1, y=0, z=9.8 (acceleration starts)
    - t=400:   x=2, y=0, z=9.8 (constant acceleration)
    - t=600:   x=2, y=1, z=9.8 (lateral acceleration starts)

    Jerk calculation between points (dt = 0.2 seconds):
    - t=0 to t=200: dx/dt = (1-0)/0.2 = 5, dy/dt = 0, dz/dt = 0
      jerk = sqrt(5^2) = 5.0 m/s^3
    - t=200 to t=400: dx/dt = (2-1)/0.2 = 5, dy/dt = 0, dz/dt = 0
      jerk = sqrt(5^2) = 5.0 m/s^3
    - t=400 to t=600: dx/dt = (2-2)/0.2 = 0, dy/dt = (1-0)/0.2 = 5, dz/dt = 0
      jerk = sqrt(5^2) = 5.0 m/s^3

    Expected: 3 jerk measurements, all = 5.0 m/s^3
    """
    acc = [
        {"timestamp": BASE_TIMESTAMP, "x": 0.0, "y": 0.0, "z": 9.8},
        {"timestamp": BASE_TIMESTAMP + 200, "x": 1.0, "y": 0.0, "z": 9.8},
        {"timestamp": BASE_TIMESTAMP + 400, "x": 2.0, "y": 0.0, "z": 9.8},
        {"timestamp": BASE_TIMESTAMP + 600, "x": 2.0, "y": 1.0, "z": 9.8},
    ]
    return pd.DataFrame(acc)


def create_varied_accelerometer() -> pd.DataFrame:
    """
    Create accelerometer data with varied jerk values.

    Points at 100ms intervals:
    - t=0:     x=0, y=0, z=0
    - t=100:   x=1, y=1, z=1 (acceleration in all axes)
    - t=200:   x=1, y=1, z=1 (stationary)
    - t=300:   x=2, y=2, z=2 (resume acceleration)

    Jerk calculations (dt = 0.1 seconds):
    - t=0 to t=100: dx=1, dy=1, dz=1, each /0.1 = 10
      jerk = sqrt(10^2 + 10^2 + 10^2) = sqrt(300) ≈ 17.32 m/s^3
    - t=100 to t=200: dx=0, dy=0, dz=0
      jerk = 0.0 m/s^3
    - t=200 to t=300: dx=1, dy=1, dz=1, each /0.1 = 10
      jerk = sqrt(300) ≈ 17.32 m/s^3
    """
    acc = [
        {"timestamp": BASE_TIMESTAMP, "x": 0.0, "y": 0.0, "z": 0.0},
        {"timestamp": BASE_TIMESTAMP + 100, "x": 1.0, "y": 1.0, "z": 1.0},
        {"timestamp": BASE_TIMESTAMP + 200, "x": 1.0, "y": 1.0, "z": 1.0},
        {"timestamp": BASE_TIMESTAMP + 300, "x": 2.0, "y": 2.0, "z": 2.0},
    ]
    return pd.DataFrame(acc)


def create_no_accelerometer() -> pd.DataFrame:
    """Create empty accelerometer data."""
    return pd.DataFrame(columns=["timestamp", "x", "y", "z"])


def create_large_gap_accelerometer() -> pd.DataFrame:
    """
    Create accelerometer data with a time gap exceeding threshold.

    Points with 1 second gap (exceeds 500ms default threshold):
    - t=0:     x=0, y=0, z=0
    - t=1000:  x=1, y=1, z=1

    Expected: No jerk values (gap too large to be meaningful)
    """
    acc = [
        {"timestamp": BASE_TIMESTAMP, "x": 0.0, "y": 0.0, "z": 0.0},
        {"timestamp": BASE_TIMESTAMP + 1000, "x": 1.0, "y": 1.0, "z": 1.0},
    ]
    return pd.DataFrame(acc)


# Expected values for tests
EXPECTED_TYPICAL_STEPS = {
    "total_steps": 8500,  # Last cumulative value
}

EXPECTED_TYPICAL_SLEEP = {
    "in_bed_duration_ms": 8 * MS_IN_HOUR,  # 28,800,000 ms
    "in_sleep_duration_ms": 7 * MS_IN_HOUR,  # 25,200,000 ms
    "in_awake_duration_ms": 15 * MS_IN_MINUTE,  # 900,000 ms
}

EXPECTED_TYPICAL_BATTERY = {
    "mean_battery": 66.25,  # (100 + 80 + 55 + 30) / 4
}

EXPECTED_SIMPLE_JERK = {
    "count": 3,  # 3 jerk measurements
    "expected_jerk": 5.0,  # All should be 5.0 m/s^3
}

EXPECTED_VARIED_JERK = {
    "count": 3,  # 3 jerk measurements
    "jerk_values": [math.sqrt(300), 0.0, math.sqrt(300)],  # ~17.32, 0, ~17.32
}
