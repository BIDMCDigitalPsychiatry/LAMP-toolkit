"""
Device feature test fixtures with known expected values.

These fixtures provide nearby_device, device_usage, and sensor data
with manually calculated expected outcomes for testing.

Nearby Device Data Schema:
    - timestamp: Event timestamp (ms)
    - type: "bluetooth" or "wifi"
    - address: Device address/identifier

Device Usage Data Schema:
    - timestamp: Event timestamp (ms)
    - applicationUsageByCategory: Dict of category -> list of usage records
        Each usage record has: usageTime (ms)

Sensor Data Schema (for data quality):
    - timestamp: Event timestamp (ms)
    - Additional sensor-specific fields
"""

from typing import List, Dict, Any

import pandas as pd

# Constants
MS_IN_SECOND = 1000
MS_IN_MINUTE = 60 * MS_IN_SECOND
MS_IN_HOUR = 60 * MS_IN_MINUTE

# Base timestamp: 8:00 AM on a test day
BASE_TIMESTAMP = 1700028000000  # 2023-11-15 08:00:00 UTC


def create_typical_nearby_devices() -> pd.DataFrame:
    """
    Create nearby device data for a typical scenario.

    Devices detected:
    - 3 unique Bluetooth devices (A, B, C)
    - 2 unique WiFi devices (X, Y)
    - Device A detected twice (should count once)

    Expected:
    - Unique Bluetooth devices: 3
    - Total nearby device records: 6
    """
    devices = [
        {"timestamp": BASE_TIMESTAMP, "type": "bluetooth", "address": "device_A"},
        {
            "timestamp": BASE_TIMESTAMP + 10 * MS_IN_MINUTE,
            "type": "bluetooth",
            "address": "device_B",
        },
        {
            "timestamp": BASE_TIMESTAMP + 20 * MS_IN_MINUTE,
            "type": "bluetooth",
            "address": "device_A",
        },  # duplicate
        {
            "timestamp": BASE_TIMESTAMP + 30 * MS_IN_MINUTE,
            "type": "bluetooth",
            "address": "device_C",
        },
        {"timestamp": BASE_TIMESTAMP + 40 * MS_IN_MINUTE, "type": "wifi", "address": "network_X"},
        {"timestamp": BASE_TIMESTAMP + 50 * MS_IN_MINUTE, "type": "wifi", "address": "network_Y"},
    ]
    return pd.DataFrame(devices)


def create_no_nearby_devices() -> pd.DataFrame:
    """Create empty nearby device data."""
    return pd.DataFrame(columns=["timestamp", "type", "address"])


def create_typical_device_usage() -> pd.DataFrame:
    """
    Create device usage data for a typical day.

    Usage breakdown:
    - Social: 30 minutes (1,800,000 ms)
    - Entertainment: 45 minutes (2,700,000 ms)
    - Productivity: 60 minutes (3,600,000 ms)
    - Games: 15 minutes (900,000 ms)

    Expected totals:
    - All categories: 150 minutes (9,000,000 ms)
    - Social only: 30 minutes (1,800,000 ms)
    """
    usage_records = [
        {
            "timestamp": BASE_TIMESTAMP,
            "applicationUsageByCategory": {
                "SRDeviceUsageCategorySocialNetworking": [
                    {"usageTime": 20 * MS_IN_MINUTE},
                    {"usageTime": 10 * MS_IN_MINUTE},
                ],
                "SRDeviceUsageCategoryEntertainment": [
                    {"usageTime": 45 * MS_IN_MINUTE},
                ],
            },
        },
        {
            "timestamp": BASE_TIMESTAMP + 6 * MS_IN_HOUR,
            "applicationUsageByCategory": {
                "SRDeviceUsageCategoryProductivity": [
                    {"usageTime": 30 * MS_IN_MINUTE},
                    {"usageTime": 30 * MS_IN_MINUTE},
                ],
                "SRDeviceUsageCategoryGames": [
                    {"usageTime": 15 * MS_IN_MINUTE},
                ],
            },
        },
    ]
    return pd.DataFrame(usage_records)


def create_no_device_usage() -> pd.DataFrame:
    """Create empty device usage data."""
    return pd.DataFrame(columns=["timestamp", "applicationUsageByCategory"])


def create_regular_sensor_data() -> pd.DataFrame:
    """
    Create sensor data with regular intervals.

    Data points every 10 minutes for 1 hour (6 points).
    With 10-minute bins, all bins are covered.

    Expected data quality: 100% (6/6 bins have data)
    """
    timestamps = [
        BASE_TIMESTAMP,
        BASE_TIMESTAMP + 10 * MS_IN_MINUTE,
        BASE_TIMESTAMP + 20 * MS_IN_MINUTE,
        BASE_TIMESTAMP + 30 * MS_IN_MINUTE,
        BASE_TIMESTAMP + 40 * MS_IN_MINUTE,
        BASE_TIMESTAMP + 50 * MS_IN_MINUTE,
    ]
    return pd.DataFrame({"timestamp": timestamps})


def create_sparse_sensor_data() -> pd.DataFrame:
    """
    Create sensor data with gaps.

    Data points at 0, 20, 40 minutes only.
    With 10-minute bins over 1 hour:
    - Bin 0-10: has data (0 min)
    - Bin 10-20: no data
    - Bin 20-30: has data (20 min)
    - Bin 30-40: no data
    - Bin 40-50: has data (40 min)
    - Bin 50-60: no data

    Expected data quality: 50% (3/6 bins have data)
    """
    timestamps = [
        BASE_TIMESTAMP,
        BASE_TIMESTAMP + 20 * MS_IN_MINUTE,
        BASE_TIMESTAMP + 40 * MS_IN_MINUTE,
    ]
    return pd.DataFrame({"timestamp": timestamps})


def create_no_sensor_data() -> pd.DataFrame:
    """Create empty sensor data."""
    return pd.DataFrame(columns=["timestamp"])


# Expected values for tests
EXPECTED_NEARBY_DEVICES = {
    "unique_bluetooth": 3,
    "total_records": 6,
}

EXPECTED_DEVICE_USAGE = {
    "all_categories_ms": 150 * MS_IN_MINUTE,  # 9,000,000 ms
    "social_ms": 30 * MS_IN_MINUTE,  # 1,800,000 ms
    "entertainment_ms": 45 * MS_IN_MINUTE,  # 2,700,000 ms
    "productivity_ms": 60 * MS_IN_MINUTE,  # 3,600,000 ms
    "games_ms": 15 * MS_IN_MINUTE,  # 900,000 ms
}

EXPECTED_DATA_QUALITY = {
    "regular_quality": 1.0,  # 100%
    "sparse_quality": 0.5,  # 50%
}
