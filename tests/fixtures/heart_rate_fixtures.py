"""
Heart rate test fixtures with known expected values.

These fixtures provide heart rate data with manually calculated expected
outcomes for testing all feature types: mean, min, max, std, median,
resting (5th percentile), and hrv_rmssd.

Heart Rate Data Schema:
    - timestamp: Event timestamp (ms)
    - value: Heart rate in BPM
"""

import math
from typing import Dict

import numpy as np
import pandas as pd

# Constants
MS_IN_SECOND = 1000
MS_IN_MINUTE = 60 * MS_IN_SECOND
MS_IN_HOUR = 60 * MS_IN_MINUTE
MS_IN_DAY = 24 * MS_IN_HOUR

# Base timestamp: midnight on a test day
BASE_TIMESTAMP = 1700006400000  # 2023-11-15 00:00:00 UTC


def create_simple_heart_rate() -> pd.DataFrame:
    """
    Create simple heart rate data with easy-to-verify statistics.

    Values: [60, 70, 80, 90, 100] BPM (5 values)

    Expected statistics:
    - mean: (60 + 70 + 80 + 90 + 100) / 5 = 80.0 BPM
    - min: 60 BPM
    - max: 100 BPM
    - std: sqrt(((60-80)^2 + (70-80)^2 + (80-80)^2 + (90-80)^2 + (100-80)^2) / 5)
         = sqrt((400 + 100 + 0 + 100 + 400) / 5) = sqrt(200) = 14.142... BPM
    - median: 80 BPM (middle value)
    - resting (5th percentile): np.percentile([60,70,80,90,100], 5) = 61.6 BPM

    RMSSD calculation:
    - RR intervals (ms): 60000/60=1000, 60000/70=857.14, 60000/80=750,
                        60000/90=666.67, 60000/100=600
    - Successive diffs: [857.14-1000, 750-857.14, 666.67-750, 600-666.67]
                      = [-142.86, -107.14, -83.33, -66.67]
    - Squared: [20408.16, 11478.59, 6943.89, 4444.89]
    - Mean of squared: 10818.88
    - RMSSD: sqrt(10818.88) = 104.01 ms
    """
    hr = [
        {"timestamp": BASE_TIMESTAMP + 1 * MS_IN_HOUR, "value": 60},
        {"timestamp": BASE_TIMESTAMP + 2 * MS_IN_HOUR, "value": 70},
        {"timestamp": BASE_TIMESTAMP + 3 * MS_IN_HOUR, "value": 80},
        {"timestamp": BASE_TIMESTAMP + 4 * MS_IN_HOUR, "value": 90},
        {"timestamp": BASE_TIMESTAMP + 5 * MS_IN_HOUR, "value": 100},
    ]
    return pd.DataFrame(hr)


def create_constant_heart_rate() -> pd.DataFrame:
    """
    Create constant heart rate data (all same value).

    Values: [72, 72, 72, 72] BPM

    Expected statistics:
    - mean: 72.0 BPM
    - min: 72 BPM
    - max: 72 BPM
    - std: 0.0 BPM
    - median: 72 BPM
    - resting: 72 BPM (5th percentile of constant = constant)
    - hrv_rmssd: 0.0 ms (no variation = all diffs are 0)
    """
    hr = [
        {"timestamp": BASE_TIMESTAMP + 1 * MS_IN_HOUR, "value": 72},
        {"timestamp": BASE_TIMESTAMP + 2 * MS_IN_HOUR, "value": 72},
        {"timestamp": BASE_TIMESTAMP + 3 * MS_IN_HOUR, "value": 72},
        {"timestamp": BASE_TIMESTAMP + 4 * MS_IN_HOUR, "value": 72},
    ]
    return pd.DataFrame(hr)


def create_alternating_heart_rate() -> pd.DataFrame:
    """
    Create alternating heart rate data for predictable RMSSD.

    Values: [60, 80, 60, 80] BPM (alternating pattern)

    Expected statistics:
    - mean: (60 + 80 + 60 + 80) / 4 = 70.0 BPM
    - min: 60 BPM
    - max: 80 BPM
    - std: sqrt(((60-70)^2 + (80-70)^2 + (60-70)^2 + (80-70)^2) / 4)
         = sqrt((100 + 100 + 100 + 100) / 4) = sqrt(100) = 10.0 BPM
    - median: (60 + 80) / 2 = 70.0 BPM (average of middle two when sorted)
    - resting: np.percentile([60,80,60,80], 5) = 60.0 BPM

    RMSSD calculation:
    - RR intervals: 60000/60=1000, 60000/80=750, 60000/60=1000, 60000/80=750
    - Successive diffs: [750-1000, 1000-750, 750-1000] = [-250, 250, -250]
    - Squared: [62500, 62500, 62500]
    - Mean: 62500
    - RMSSD: sqrt(62500) = 250.0 ms
    """
    hr = [
        {"timestamp": BASE_TIMESTAMP + 1 * MS_IN_HOUR, "value": 60},
        {"timestamp": BASE_TIMESTAMP + 2 * MS_IN_HOUR, "value": 80},
        {"timestamp": BASE_TIMESTAMP + 3 * MS_IN_HOUR, "value": 60},
        {"timestamp": BASE_TIMESTAMP + 4 * MS_IN_HOUR, "value": 80},
    ]
    return pd.DataFrame(hr)


def create_two_day_heart_rate() -> pd.DataFrame:
    """
    Create heart rate data spanning two days for resolution testing.

    Day 1 (BASE_TIMESTAMP to BASE_TIMESTAMP + MS_IN_DAY):
    - Values: [60, 70, 80] at hours 8, 12, 18
    - Day 1 mean: (60 + 70 + 80) / 3 = 70.0 BPM

    Day 2 (BASE_TIMESTAMP + MS_IN_DAY to BASE_TIMESTAMP + 2*MS_IN_DAY):
    - Values: [90, 100, 110] at hours 8, 12, 18
    - Day 2 mean: (90 + 100 + 110) / 3 = 100.0 BPM
    """
    hr = [
        # Day 1
        {"timestamp": BASE_TIMESTAMP + 8 * MS_IN_HOUR, "value": 60},
        {"timestamp": BASE_TIMESTAMP + 12 * MS_IN_HOUR, "value": 70},
        {"timestamp": BASE_TIMESTAMP + 18 * MS_IN_HOUR, "value": 80},
        # Day 2
        {"timestamp": BASE_TIMESTAMP + MS_IN_DAY + 8 * MS_IN_HOUR, "value": 90},
        {"timestamp": BASE_TIMESTAMP + MS_IN_DAY + 12 * MS_IN_HOUR, "value": 100},
        {"timestamp": BASE_TIMESTAMP + MS_IN_DAY + 18 * MS_IN_HOUR, "value": 110},
    ]
    return pd.DataFrame(hr)


def create_resting_heart_rate_data() -> pd.DataFrame:
    """
    Create data specifically for testing resting heart rate (5th percentile).

    Values: [50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120]
    (15 values ranging from 50 to 120)

    5th percentile of sorted array = value at position 0.7 (5% of 15 - 1 = 0.7)
    np.percentile([50,55,...,120], 5) = 50 + 0.7 * (55-50) = 53.5 BPM
    """
    values = list(range(50, 125, 5))  # [50, 55, 60, ..., 120]
    hr = []
    for i, val in enumerate(values):
        hr.append({
            "timestamp": BASE_TIMESTAMP + i * MS_IN_HOUR,
            "value": val
        })
    return pd.DataFrame(hr)


def create_single_value_heart_rate() -> pd.DataFrame:
    """
    Create heart rate data with single value.

    Expected: Most features return the single value, RMSSD returns NaN
    """
    return pd.DataFrame([
        {"timestamp": BASE_TIMESTAMP + 1 * MS_IN_HOUR, "value": 75}
    ])


def create_empty_heart_rate() -> pd.DataFrame:
    """Create empty heart rate data."""
    return pd.DataFrame(columns=["timestamp", "value"])


def create_heart_rate_with_nan() -> pd.DataFrame:
    """
    Create heart rate data containing NaN values.

    Values: [60, NaN, 80, NaN, 100] - NaNs should be filtered out
    Effective values: [60, 80, 100]
    - mean: 80.0 BPM
    """
    return pd.DataFrame([
        {"timestamp": BASE_TIMESTAMP + 1 * MS_IN_HOUR, "value": 60},
        {"timestamp": BASE_TIMESTAMP + 2 * MS_IN_HOUR, "value": float('nan')},
        {"timestamp": BASE_TIMESTAMP + 3 * MS_IN_HOUR, "value": 80},
        {"timestamp": BASE_TIMESTAMP + 4 * MS_IN_HOUR, "value": float('nan')},
        {"timestamp": BASE_TIMESTAMP + 5 * MS_IN_HOUR, "value": 100},
    ])


# Manually computed expected values for tests
# Using numpy to compute exact expected values for verification

_simple_values = np.array([60, 70, 80, 90, 100])
_simple_rr = 60000 / _simple_values
_simple_diffs = np.diff(_simple_rr)
EXPECTED_SIMPLE_HR = {
    "mean": float(np.mean(_simple_values)),  # 80.0
    "min": float(np.min(_simple_values)),  # 60.0
    "max": float(np.max(_simple_values)),  # 100.0
    "std": float(np.std(_simple_values)),  # 14.142...
    "median": float(np.median(_simple_values)),  # 80.0
    "resting": float(np.percentile(_simple_values, 5)),  # 61.6
    "hrv_rmssd": float(np.sqrt(np.mean(_simple_diffs ** 2))),  # ~104.01
}

_constant_values = np.array([72, 72, 72, 72])
EXPECTED_CONSTANT_HR = {
    "mean": 72.0,
    "min": 72.0,
    "max": 72.0,
    "std": 0.0,
    "median": 72.0,
    "resting": 72.0,
    "hrv_rmssd": 0.0,
}

_alternating_values = np.array([60, 80, 60, 80])
_alternating_rr = 60000 / _alternating_values
_alternating_diffs = np.diff(_alternating_rr)
EXPECTED_ALTERNATING_HR = {
    "mean": float(np.mean(_alternating_values)),  # 70.0
    "min": float(np.min(_alternating_values)),  # 60.0
    "max": float(np.max(_alternating_values)),  # 80.0
    "std": float(np.std(_alternating_values)),  # 10.0
    "median": float(np.median(_alternating_values)),  # 70.0
    "resting": float(np.percentile(_alternating_values, 5)),  # 60.0
    "hrv_rmssd": float(np.sqrt(np.mean(_alternating_diffs ** 2))),  # 250.0
}

_day1_values = np.array([60, 70, 80])
_day2_values = np.array([90, 100, 110])
EXPECTED_TWO_DAY_HR = {
    "day1_mean": float(np.mean(_day1_values)),  # 70.0
    "day2_mean": float(np.mean(_day2_values)),  # 100.0
    "overall_mean": float(np.mean(np.concatenate([_day1_values, _day2_values]))),  # 85.0
}

_resting_values = np.array(list(range(50, 125, 5)))
EXPECTED_RESTING_HR = {
    "resting": float(np.percentile(_resting_values, 5)),  # 53.5
}

# Values after filtering NaN
_nan_filtered_values = np.array([60, 80, 100])
EXPECTED_NAN_HR = {
    "mean": float(np.mean(_nan_filtered_values)),  # 80.0
}

# Time constants for resolution tests
TIME_CONSTANTS = {
    "base_timestamp": BASE_TIMESTAMP,
    "ms_in_day": MS_IN_DAY,
    "ms_in_hour": MS_IN_HOUR,
}
