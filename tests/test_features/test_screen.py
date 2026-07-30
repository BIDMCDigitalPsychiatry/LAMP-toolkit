"""
Tests for screen features.

These tests use fixtures with known expected values to verify
the correctness of screen feature implementations.
"""

import pandas as pd
import pytest

from tests.fixtures.screen_fixtures import (
    create_typical_day_screen,
    create_no_screen_activity,
    create_continuous_usage,
    create_rapid_events,
    create_typical_device_usage,
    create_no_device_usage,
    EXPECTED_TYPICAL_DAY,
    EXPECTED_NO_ACTIVITY,
    EXPECTED_CONTINUOUS,
    EXPECTED_DEVICE_USAGE,
    MS_IN_MINUTE,
    MS_IN_HOUR,
)

from lamp_toolkit.features.screen.screen_active import screen_active
from lamp_toolkit.features.screen.screen_duration import screen_duration
from lamp_toolkit.features.screen.screen_unlocks import screen_unlocks
from lamp_toolkit.features.screen.screen_unlock_duration import screen_unlock_duration
from lamp_toolkit.features.screen.screen_wakes import screen_wakes


class TestScreenActive:
    """Tests for screen active bout detection."""

    def test_typical_day_bout_count(self):
        """Test that we detect the correct number of screen active bouts."""
        device_data = create_typical_day_screen()
        result = screen_active(data=device_data)

        assert isinstance(result, pd.DataFrame)
        assert len(result) == EXPECTED_TYPICAL_DAY["num_bouts"]

    def test_typical_day_bout_durations(self):
        """Test that bout durations are correct."""
        device_data = create_typical_day_screen()
        result = screen_active(data=device_data)

        expected_durations = EXPECTED_TYPICAL_DAY["bout_durations_ms"]
        actual_durations = result["duration_ms"].tolist()

        assert len(actual_durations) == len(expected_durations)
        for actual, expected in zip(actual_durations, expected_durations):
            assert actual == expected

    def test_no_activity_returns_empty(self):
        """Test that no screen-on events returns empty."""
        device_data = create_no_screen_activity()
        result = screen_active(data=device_data)

        assert isinstance(result, pd.DataFrame)
        assert len(result) == EXPECTED_NO_ACTIVITY["num_bouts"]

    def test_continuous_usage(self):
        """Test detection of continuous screen usage."""
        device_data = create_continuous_usage()
        result = screen_active(data=device_data)

        assert len(result) == EXPECTED_CONTINUOUS["num_bouts"]
        assert result.iloc[0]["duration_ms"] == EXPECTED_CONTINUOUS["duration_ms"]

    def test_rapid_events_handled(self):
        """Test that rapid consecutive events are handled correctly."""
        device_data = create_rapid_events()
        result = screen_active(data=device_data)

        # Should be treated as a single bout
        assert len(result) == 1
        # Duration should be from first on to off
        assert result.iloc[0]["duration_ms"] == 5 * MS_IN_MINUTE

    def test_screen_active_has_required_columns(self):
        """Test that output has all required columns."""
        device_data = create_typical_day_screen()
        result = screen_active(data=device_data)

        required_columns = ["start", "end", "duration_ms"]
        for col in required_columns:
            assert col in result.columns, f"Missing column: {col}"

    def test_bout_timestamps_valid(self):
        """Test that bout timestamps are valid (end > start)."""
        device_data = create_typical_day_screen()
        result = screen_active(data=device_data)

        for _, row in result.iterrows():
            assert row["end"] > row["start"]
            assert row["duration_ms"] == row["end"] - row["start"]

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = screen_active(data=pd.DataFrame())
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0


class TestScreenDuration:
    """Tests for screen duration calculation."""

    def test_typical_day_duration(self):
        """Test total screen duration for typical day."""
        device_data = create_typical_day_screen()
        result = screen_duration(data=device_data)

        expected_ms = EXPECTED_TYPICAL_DAY["total_duration_ms"]
        assert result == expected_ms

    def test_no_activity_zero_duration(self):
        """Test that no activity gives zero duration."""
        device_data = create_no_screen_activity()
        result = screen_duration(data=device_data)

        assert result == 0 or result is None

    def test_continuous_usage_duration(self):
        """Test duration for continuous usage."""
        device_data = create_continuous_usage()
        result = screen_duration(data=device_data)

        assert result == EXPECTED_CONTINUOUS["duration_ms"]

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = screen_duration(data=pd.DataFrame())
        assert result is None or result == 0


class TestScreenUnlocks:
    """Tests for screen unlock counting."""

    def test_typical_day_unlocks(self):
        """Test unlock count for typical day."""
        device_data = create_typical_day_screen()
        result = screen_unlocks(data=device_data)

        # Count unlock events (value == 3) in the fixture
        # Looking at create_typical_day_screen: 3 unlocks (8:30, 12:00, 6:00)
        assert result == 3

    def test_no_unlocks(self):
        """Test when there are no unlock events."""
        device_data = create_no_screen_activity()
        result = screen_unlocks(data=device_data)

        assert result == 0

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = screen_unlocks(data=pd.DataFrame())
        assert result is None or result == 0


class TestScreenUnlockDuration:
    """Tests for screen unlock duration calculation."""

    def test_typical_day_unlock_duration(self):
        """Test total unlock duration for typical day."""
        device_usage = create_typical_device_usage()
        result = screen_unlock_duration(data=device_usage)

        expected_ms = EXPECTED_DEVICE_USAGE["total_unlock_duration_ms"]
        assert result == expected_ms

    def test_no_usage_returns_none(self):
        """Test that no usage data returns None."""
        device_usage = create_no_device_usage()
        result = screen_unlock_duration(data=device_usage)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = screen_unlock_duration(data=pd.DataFrame())
        assert result is None


class TestScreenWakes:
    """Tests for screen wake counting."""

    def test_typical_day_wakes(self):
        """Test total screen wakes for typical day."""
        device_usage = create_typical_device_usage()
        result = screen_wakes(data=device_usage)

        expected = EXPECTED_DEVICE_USAGE["total_screen_wakes"]
        assert result == expected

    def test_no_usage_returns_none(self):
        """Test that no usage data returns None."""
        device_usage = create_no_device_usage()
        result = screen_wakes(data=device_usage)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = screen_wakes(data=pd.DataFrame())
        assert result is None
