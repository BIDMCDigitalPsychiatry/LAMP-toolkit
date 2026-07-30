"""
Pytest configuration and shared fixtures.
"""

import datetime
from typing import List, Dict, Any

import pandas as pd
import pytest


@pytest.fixture
def sample_gps_data() -> pd.DataFrame:
    """Sample GPS data for testing location features."""
    return pd.DataFrame(
        [
            {
                "timestamp": 1700000000000,
                "latitude": 42.3601,
                "longitude": -71.0589,
                "accuracy": 10,
            },
            {
                "timestamp": 1700000060000,
                "latitude": 42.3602,
                "longitude": -71.0590,
                "accuracy": 10,
            },
            {
                "timestamp": 1700000120000,
                "latitude": 42.3603,
                "longitude": -71.0591,
                "accuracy": 10,
            },
            {
                "timestamp": 1700000180000,
                "latitude": 42.3650,
                "longitude": -71.0600,
                "accuracy": 15,
            },
            {
                "timestamp": 1700000240000,
                "latitude": 42.3700,
                "longitude": -71.0610,
                "accuracy": 10,
            },
            {
                "timestamp": 1700000300000,
                "latitude": 42.3601,
                "longitude": -71.0589,
                "accuracy": 10,
            },
        ]
    )


@pytest.fixture
def sample_device_state_data() -> pd.DataFrame:
    """Sample device state data for testing screen features."""
    return pd.DataFrame(
        [
            {"timestamp": 1700000000000, "screen_state": 1},  # Screen on
            {"timestamp": 1700000060000, "screen_state": 0},  # Screen off
            {"timestamp": 1700000120000, "screen_state": 1},  # Screen on
            {"timestamp": 1700000300000, "screen_state": 0},  # Screen off
        ]
    )


@pytest.fixture
def sample_steps_data() -> pd.DataFrame:
    """Sample steps data for testing health features."""
    return pd.DataFrame(
        [
            {"timestamp": 1700000000000, "value": 100},
            {"timestamp": 1700003600000, "value": 250},
            {"timestamp": 1700007200000, "value": 500},
            {"timestamp": 1700010800000, "value": 150},
        ]
    )


@pytest.fixture
def sample_survey_data() -> List[Dict[str, Any]]:
    """Sample survey response data for testing activity features."""
    return [
        {
            "timestamp": 1700000000000,
            "activity": "survey_001",
            "duration": 120000,
            "temporal_slices": [
                {"item": "I felt happy today", "value": "Agree", "duration": 5000},
                {"item": "I felt anxious today", "value": "Disagree", "duration": 3000},
            ],
        },
        {
            "timestamp": 1700086400000,
            "activity": "survey_001",
            "duration": 90000,
            "temporal_slices": [
                {"item": "I felt happy today", "value": "Strongly Agree", "duration": 4000},
                {"item": "I felt anxious today", "value": "Agree", "duration": 2500},
            ],
        },
    ]


@pytest.fixture
def time_range():
    """Default time range for tests (7 days)."""
    end = 1700086400000  # Fixed timestamp for reproducibility
    start = end - (7 * 24 * 60 * 60 * 1000)  # 7 days before
    return start, end
