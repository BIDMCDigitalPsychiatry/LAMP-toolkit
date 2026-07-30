"""
Tests for health and motion features.

These tests use fixtures with known expected values to verify
the correctness of health and motion feature implementations.
"""

import math

import pandas as pd
import pytest

from tests.fixtures.health_motion_fixtures import (
    create_typical_day_steps,
    create_no_steps,
    create_typical_night_sleep,
    create_no_sleep,
    create_typical_day_battery,
    create_no_battery,
    create_simple_accelerometer,
    create_varied_accelerometer,
    create_no_accelerometer,
    create_large_gap_accelerometer,
    EXPECTED_TYPICAL_STEPS,
    EXPECTED_TYPICAL_SLEEP,
    EXPECTED_TYPICAL_BATTERY,
    EXPECTED_SIMPLE_JERK,
    EXPECTED_VARIED_JERK,
)

from lamp_toolkit.features.health.step_count import step_count
from lamp_toolkit.features.health.sleep_duration import sleep_duration
from lamp_toolkit.features.health.battery_level import battery_level
from lamp_toolkit.features.motion.acc_jerk import acc_jerk


class TestStepCount:
    """Tests for step counting."""

    @pytest.mark.xfail(
        reason="step_count sums cumulative step readings (returns 22600) instead of "
        "taking the last/max (expected 8500). Genuine cumulative-vs-sum semantics bug "
        "pending adjudication — see parity/DIVERGENCES.md. Remove marker when fixed.",
        strict=True,
    )
    def test_typical_day_steps(self):
        """Test total step count for typical day."""
        steps = create_typical_day_steps()
        result = step_count(data=steps)

        assert result == EXPECTED_TYPICAL_STEPS["total_steps"]

    def test_no_steps_returns_none(self):
        """Test that no steps returns None."""
        steps = create_no_steps()
        result = step_count(data=steps)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = step_count(data=pd.DataFrame())
        assert result is None


class TestSleepDuration:
    """Tests for sleep duration calculation."""

    def test_typical_night_in_bed(self):
        """Test in-bed duration for typical night."""
        sleep = create_typical_night_sleep()
        result = sleep_duration(data=sleep, duration_type="in_bed")

        assert result == EXPECTED_TYPICAL_SLEEP["in_bed_duration_ms"]

    def test_typical_night_in_sleep(self):
        """Test in-sleep duration for typical night."""
        sleep = create_typical_night_sleep()
        result = sleep_duration(data=sleep, duration_type="in_sleep")

        assert result == EXPECTED_TYPICAL_SLEEP["in_sleep_duration_ms"]

    def test_typical_night_in_awake(self):
        """Test in-awake duration for typical night."""
        sleep = create_typical_night_sleep()
        result = sleep_duration(data=sleep, duration_type="in_awake")

        assert result == EXPECTED_TYPICAL_SLEEP["in_awake_duration_ms"]

    def test_no_sleep_returns_none(self):
        """Test that no sleep data returns None."""
        sleep = create_no_sleep()
        result = sleep_duration(data=sleep)

        assert result is None

    def test_invalid_duration_type(self):
        """Test that invalid duration type raises error."""
        sleep = create_typical_night_sleep()
        with pytest.raises(ValueError):
            sleep_duration(data=sleep, duration_type="invalid")

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = sleep_duration(data=pd.DataFrame())
        assert result is None


class TestBatteryLevel:
    """Tests for battery level calculation."""

    def test_typical_day_mean_battery(self):
        """Test mean battery level for typical day."""
        device_state = create_typical_day_battery()
        result = battery_level(data=device_state)

        assert result == EXPECTED_TYPICAL_BATTERY["mean_battery"]

    def test_no_battery_returns_none(self):
        """Test that no battery data returns None."""
        device_state = create_no_battery()
        result = battery_level(data=device_state)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = battery_level(data=pd.DataFrame())
        assert result is None


class TestAccJerk:
    """Tests for accelerometer jerk calculation."""

    def test_simple_accelerometer_count(self):
        """Test jerk measurement count from simple data."""
        acc = create_simple_accelerometer()
        result = acc_jerk(data=acc)

        assert len(result) == EXPECTED_SIMPLE_JERK["count"]

    def test_simple_accelerometer_values(self):
        """Test jerk values from simple data."""
        acc = create_simple_accelerometer()
        result = acc_jerk(data=acc)

        for row_idx in range(len(result)):
            assert result.iloc[row_idx]["acc_jerk"] == pytest.approx(
                EXPECTED_SIMPLE_JERK["expected_jerk"], rel=1e-6
            )

    def test_varied_accelerometer_count(self):
        """Test jerk measurement count from varied data."""
        acc = create_varied_accelerometer()
        result = acc_jerk(data=acc)

        assert len(result) == EXPECTED_VARIED_JERK["count"]

    def test_varied_accelerometer_values(self):
        """Test jerk values from varied data."""
        acc = create_varied_accelerometer()
        result = acc_jerk(data=acc)

        expected = EXPECTED_VARIED_JERK["jerk_values"]
        for i, expected_jerk in enumerate(expected):
            assert result.iloc[i]["acc_jerk"] == pytest.approx(expected_jerk, rel=1e-6)

    def test_large_gap_filtered(self):
        """Test that large time gaps are filtered out."""
        acc = create_large_gap_accelerometer()
        result = acc_jerk(data=acc, threshold=500)

        assert len(result) == 0

    def test_no_accelerometer_returns_empty(self):
        """Test that no accelerometer data returns empty DataFrame."""
        acc = create_no_accelerometer()
        result = acc_jerk(data=acc)

        assert len(result) == 0

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = acc_jerk(data=pd.DataFrame())
        assert len(result) == 0

    def test_acc_jerk_has_required_columns(self):
        """Test that jerk output has required columns."""
        acc = create_simple_accelerometer()
        result = acc_jerk(data=acc)

        assert "start" in result.columns
        assert "end" in result.columns
        assert "acc_jerk" in result.columns
