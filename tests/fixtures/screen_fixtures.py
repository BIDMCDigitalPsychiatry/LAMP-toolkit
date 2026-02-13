"""
Screen test fixtures with known expected values.

These fixtures provide device_state data with manually calculated expected outcomes
for testing screen features (screen_active, screen_duration, screen_unlocks).

Device state values:
    0 --> screen_on
    1 --> screen_off
    2 --> locked
    3 --> unlocked

Test Scenario: Typical Day Screen Usage
=======================================
A participant's typical day with screen events:
- 8:00 AM: Screen on (wake up, check phone)
- 8:05 AM: Screen off
- 8:30 AM: Unlock (check messages)
- 8:35 AM: Lock
- 12:00 PM: Unlock (lunch break)
- 12:30 PM: Lock
- 6:00 PM: Unlock (evening usage)
- 7:00 PM: Lock

Expected Results:
- screen_active bouts: 4 bouts
- Total screen_duration: 5+5+30+60 = 100 minutes = 6,000,000 ms
"""

from typing import List, Dict, Any

import pandas as pd

# Constants
MS_IN_MINUTE = 60 * 1000
MS_IN_HOUR = 60 * MS_IN_MINUTE
MS_IN_DAY = 24 * MS_IN_HOUR

# Base timestamp: 8:00 AM on a test day
BASE_TIMESTAMP = 1700028000000  # 2023-11-15 08:00:00 UTC

# Device state values
SCREEN_ON = 0
SCREEN_OFF = 1
LOCKED = 2
UNLOCKED = 3


def _create_event(timestamp: int, state: int) -> Dict[str, Any]:
    """Create a device_state event."""
    return {
        "timestamp": timestamp,
        "value": state,
    }


def create_typical_day_screen() -> pd.DataFrame:
    """
    Create device_state data for a typical day.

    Timeline:
    - 8:00 AM: Screen on (0) - wake up check
    - 8:05 AM: Screen off (1) - 5 min bout
    - 8:30 AM: Unlock (3) - check messages
    - 8:35 AM: Lock (2) - 5 min bout
    - 12:00 PM: Unlock (3) - lunch break
    - 12:30 PM: Lock (2) - 30 min bout
    - 6:00 PM: Unlock (3) - evening usage
    - 7:00 PM: Lock (2) - 60 min bout

    Expected bouts:
    1. 8:00-8:05 (5 min)
    2. 8:30-8:35 (5 min)
    3. 12:00-12:30 (30 min)
    4. 6:00-7:00 (60 min)

    Total: 100 minutes = 6,000,000 ms
    """
    events = [
        # Morning check (8:00-8:05)
        _create_event(BASE_TIMESTAMP, SCREEN_ON),
        _create_event(BASE_TIMESTAMP + 5 * MS_IN_MINUTE, SCREEN_OFF),

        # Message check (8:30-8:35)
        _create_event(BASE_TIMESTAMP + 30 * MS_IN_MINUTE, UNLOCKED),
        _create_event(BASE_TIMESTAMP + 35 * MS_IN_MINUTE, LOCKED),

        # Lunch break (12:00-12:30) - 4 hours after 8AM
        _create_event(BASE_TIMESTAMP + 4 * MS_IN_HOUR, UNLOCKED),
        _create_event(BASE_TIMESTAMP + 4 * MS_IN_HOUR + 30 * MS_IN_MINUTE, LOCKED),

        # Evening usage (6:00-7:00) - 10 hours after 8AM
        _create_event(BASE_TIMESTAMP + 10 * MS_IN_HOUR, UNLOCKED),
        _create_event(BASE_TIMESTAMP + 11 * MS_IN_HOUR, LOCKED),
    ]

    return pd.DataFrame(events)


def create_no_screen_activity() -> pd.DataFrame:
    """
    Create device_state data with no screen on events.

    Only screen off/locked events - no active screen time.
    """
    events = [
        _create_event(BASE_TIMESTAMP, SCREEN_OFF),
        _create_event(BASE_TIMESTAMP + MS_IN_HOUR, LOCKED),
        _create_event(BASE_TIMESTAMP + 2 * MS_IN_HOUR, SCREEN_OFF),
    ]
    return pd.DataFrame(events)


def create_continuous_usage() -> pd.DataFrame:
    """
    Create device_state data for continuous screen usage.

    Screen on for 2 hours straight (should be filtered if above threshold).

    Timeline:
    - 8:00 AM: Screen on
    - 10:00 AM: Screen off (2 hour bout)
    """
    events = [
        _create_event(BASE_TIMESTAMP, SCREEN_ON),
        _create_event(BASE_TIMESTAMP + 2 * MS_IN_HOUR, SCREEN_OFF),
    ]
    return pd.DataFrame(events)


def create_rapid_events() -> pd.DataFrame:
    """
    Create device_state data with rapid consecutive events.

    Tests handling of events less than 1 second apart (should be skipped).

    Timeline:
    - 8:00:00.000: Screen on
    - 8:00:00.500: Screen on (duplicate, <1s apart)
    - 8:05:00.000: Screen off
    """
    events = [
        _create_event(BASE_TIMESTAMP, SCREEN_ON),
        _create_event(BASE_TIMESTAMP + 500, SCREEN_ON),  # 500ms later
        _create_event(BASE_TIMESTAMP + 5 * MS_IN_MINUTE, SCREEN_OFF),
    ]
    return pd.DataFrame(events)


# Expected values for tests
EXPECTED_TYPICAL_DAY = {
    "num_bouts": 4,
    "total_duration_ms": 100 * MS_IN_MINUTE,  # 100 minutes
    "bout_durations_ms": [
        5 * MS_IN_MINUTE,   # 8:00-8:05
        5 * MS_IN_MINUTE,   # 8:30-8:35
        30 * MS_IN_MINUTE,  # 12:00-12:30
        60 * MS_IN_MINUTE,  # 6:00-7:00
    ],
}

EXPECTED_NO_ACTIVITY = {
    "num_bouts": 0,
    "total_duration_ms": 0,
}

EXPECTED_CONTINUOUS = {
    "num_bouts": 1,
    "duration_ms": 2 * MS_IN_HOUR,  # 2 hours
}

EXPECTED_RAPID = {
    "num_bouts": 1,
    "duration_ms": 5 * MS_IN_MINUTE,  # Should treat as single 5-min bout
}


# ============================================================================
# DEVICE USAGE FIXTURES (for screen_unlock_duration, screen_wakes)
# ============================================================================

def create_typical_device_usage() -> pd.DataFrame:
    """
    Create device_usage data with unlock durations and screen wakes.

    Two time periods:
    - Period 1: 30 minutes unlock duration, 5 screen wakes
    - Period 2: 45 minutes unlock duration, 8 screen wakes

    Expected totals:
    - Total unlock duration: 75 minutes = 4,500,000 ms
    - Total screen wakes: 13
    """
    usage = [
        {
            "timestamp": BASE_TIMESTAMP,
            "totalUnlockDuration": 30 * MS_IN_MINUTE,
            "totalScreenWakes": 5,
        },
        {
            "timestamp": BASE_TIMESTAMP + 6 * MS_IN_HOUR,
            "totalUnlockDuration": 45 * MS_IN_MINUTE,
            "totalScreenWakes": 8,
        },
    ]
    return pd.DataFrame(usage)


def create_no_device_usage() -> pd.DataFrame:
    """Create empty device usage data."""
    return pd.DataFrame(columns=["timestamp", "totalUnlockDuration", "totalScreenWakes"])


EXPECTED_DEVICE_USAGE = {
    "total_unlock_duration_ms": 75 * MS_IN_MINUTE,  # 4,500,000 ms
    "total_screen_wakes": 13,
}
