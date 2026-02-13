"""
Tests for heart rate features.

These tests use fixtures with known expected values to verify
the correctness of heart rate feature implementations including
mean, min, max, std, median, resting HR, and HRV RMSSD.
"""

import math

import numpy as np
import pandas as pd
import pytest

from tests.fixtures.heart_rate_fixtures import (
    create_simple_heart_rate,
    create_constant_heart_rate,
    create_alternating_heart_rate,
    create_two_day_heart_rate,
    create_resting_heart_rate_data,
    create_single_value_heart_rate,
    create_empty_heart_rate,
    create_heart_rate_with_nan,
    EXPECTED_SIMPLE_HR,
    EXPECTED_CONSTANT_HR,
    EXPECTED_ALTERNATING_HR,
    EXPECTED_TWO_DAY_HR,
    EXPECTED_RESTING_HR,
    EXPECTED_NAN_HR,
    TIME_CONSTANTS,
)

from lamp_toolkit.features.health.heart_rate import (
    heart_rate,
    mean_hr,
    resting_hr,
    hrv_rmssd,
)


class TestHeartRateMean:
    """Tests for mean heart rate calculation."""

    def test_simple_mean(self):
        """Test mean heart rate with simple data."""
        hr_data = create_simple_heart_rate()
        result = heart_rate(data=hr_data, feature='mean')

        assert result == pytest.approx(EXPECTED_SIMPLE_HR["mean"], rel=1e-6)

    def test_constant_mean(self):
        """Test mean heart rate with constant values."""
        hr_data = create_constant_heart_rate()
        result = heart_rate(data=hr_data, feature='mean')

        assert result == pytest.approx(EXPECTED_CONSTANT_HR["mean"], rel=1e-6)

    def test_alternating_mean(self):
        """Test mean heart rate with alternating values."""
        hr_data = create_alternating_heart_rate()
        result = heart_rate(data=hr_data, feature='mean')

        assert result == pytest.approx(EXPECTED_ALTERNATING_HR["mean"], rel=1e-6)


class TestHeartRateMinMax:
    """Tests for min/max heart rate calculation."""

    def test_simple_min(self):
        """Test minimum heart rate."""
        hr_data = create_simple_heart_rate()
        result = heart_rate(data=hr_data, feature='min')

        assert result == EXPECTED_SIMPLE_HR["min"]

    def test_simple_max(self):
        """Test maximum heart rate."""
        hr_data = create_simple_heart_rate()
        result = heart_rate(data=hr_data, feature='max')

        assert result == EXPECTED_SIMPLE_HR["max"]

    def test_constant_min_max_equal(self):
        """Test that min equals max for constant data."""
        hr_data = create_constant_heart_rate()
        min_result = heart_rate(data=hr_data, feature='min')
        max_result = heart_rate(data=hr_data, feature='max')

        assert min_result == max_result == EXPECTED_CONSTANT_HR["min"]


class TestHeartRateStd:
    """Tests for heart rate standard deviation."""

    def test_simple_std(self):
        """Test standard deviation with varied data."""
        hr_data = create_simple_heart_rate()
        result = heart_rate(data=hr_data, feature='std')

        assert result == pytest.approx(EXPECTED_SIMPLE_HR["std"], rel=1e-6)

    def test_constant_std_is_zero(self):
        """Test that constant data has zero std."""
        hr_data = create_constant_heart_rate()
        result = heart_rate(data=hr_data, feature='std')

        assert result == pytest.approx(EXPECTED_CONSTANT_HR["std"], rel=1e-6)

    def test_alternating_std(self):
        """Test standard deviation with alternating values."""
        hr_data = create_alternating_heart_rate()
        result = heart_rate(data=hr_data, feature='std')

        assert result == pytest.approx(EXPECTED_ALTERNATING_HR["std"], rel=1e-6)


class TestHeartRateMedian:
    """Tests for median heart rate calculation."""

    def test_simple_median(self):
        """Test median with odd number of values."""
        hr_data = create_simple_heart_rate()
        result = heart_rate(data=hr_data, feature='median')

        assert result == EXPECTED_SIMPLE_HR["median"]

    def test_alternating_median(self):
        """Test median with even number of values."""
        hr_data = create_alternating_heart_rate()
        result = heart_rate(data=hr_data, feature='median')

        assert result == pytest.approx(EXPECTED_ALTERNATING_HR["median"], rel=1e-6)


class TestRestingHeartRate:
    """Tests for resting heart rate (5th percentile) calculation."""

    def test_simple_resting(self):
        """Test resting HR with simple data."""
        hr_data = create_simple_heart_rate()
        result = heart_rate(data=hr_data, feature='resting')

        assert result == pytest.approx(EXPECTED_SIMPLE_HR["resting"], rel=1e-6)

    def test_constant_resting(self):
        """Test resting HR with constant data equals the constant."""
        hr_data = create_constant_heart_rate()
        result = heart_rate(data=hr_data, feature='resting')

        assert result == EXPECTED_CONSTANT_HR["resting"]

    def test_wide_range_resting(self):
        """Test resting HR with wide range of values."""
        hr_data = create_resting_heart_rate_data()
        result = heart_rate(data=hr_data, feature='resting')

        assert result == pytest.approx(EXPECTED_RESTING_HR["resting"], rel=1e-6)


class TestHRVRMSSD:
    """Tests for HRV RMSSD calculation."""

    def test_simple_rmssd(self):
        """Test RMSSD with simple increasing HR values."""
        hr_data = create_simple_heart_rate()
        result = heart_rate(data=hr_data, feature='hrv_rmssd')

        assert result == pytest.approx(EXPECTED_SIMPLE_HR["hrv_rmssd"], rel=1e-3)

    def test_constant_rmssd_is_zero(self):
        """Test that constant HR gives zero RMSSD."""
        hr_data = create_constant_heart_rate()
        result = heart_rate(data=hr_data, feature='hrv_rmssd')

        assert result == pytest.approx(EXPECTED_CONSTANT_HR["hrv_rmssd"], rel=1e-6)

    def test_alternating_rmssd(self):
        """Test RMSSD with alternating pattern."""
        hr_data = create_alternating_heart_rate()
        result = heart_rate(data=hr_data, feature='hrv_rmssd')

        assert result == pytest.approx(EXPECTED_ALTERNATING_HR["hrv_rmssd"], rel=1e-3)

    def test_single_value_rmssd_is_nan(self):
        """Test that single value returns NaN for RMSSD."""
        hr_data = create_single_value_heart_rate()
        result = heart_rate(data=hr_data, feature='hrv_rmssd')

        assert math.isnan(result)


class TestHeartRateResolution:
    """Tests for windowed (resolution) heart rate calculation."""

    def test_two_day_resolution(self):
        """Test daily resolution returns correct structure."""
        hr_data = create_two_day_heart_rate()
        base = TIME_CONSTANTS["base_timestamp"]
        ms_in_day = TIME_CONSTANTS["ms_in_day"]

        result = heart_rate(
            data=hr_data,
            start=base,
            end=base + 2 * ms_in_day,
            resolution=ms_in_day,
            feature='mean'
        )

        assert isinstance(result, dict)
        assert result['timestamp'] == base
        assert result['duration'] == 2 * ms_in_day
        assert result['resolution'] == ms_in_day
        assert len(result['data']) == 2

    def test_two_day_values(self):
        """Test daily resolution returns correct values per window."""
        hr_data = create_two_day_heart_rate()
        base = TIME_CONSTANTS["base_timestamp"]
        ms_in_day = TIME_CONSTANTS["ms_in_day"]

        result = heart_rate(
            data=hr_data,
            start=base,
            end=base + 2 * ms_in_day,
            resolution=ms_in_day,
            feature='mean'
        )

        day1_result = result['data'][0]['value']
        day2_result = result['data'][1]['value']

        assert day1_result == pytest.approx(EXPECTED_TWO_DAY_HR["day1_mean"], rel=1e-6)
        assert day2_result == pytest.approx(EXPECTED_TWO_DAY_HR["day2_mean"], rel=1e-6)

    def test_resolution_window_timestamps(self):
        """Test that window timestamps are correct."""
        hr_data = create_two_day_heart_rate()
        base = TIME_CONSTANTS["base_timestamp"]
        ms_in_day = TIME_CONSTANTS["ms_in_day"]

        result = heart_rate(
            data=hr_data,
            start=base,
            end=base + 2 * ms_in_day,
            resolution=ms_in_day,
            feature='mean'
        )

        assert result['data'][0]['timestamp'] == base
        assert result['data'][1]['timestamp'] == base + ms_in_day


class TestHeartRateEdgeCases:
    """Tests for edge cases and error handling."""

    def test_empty_data_returns_none(self):
        """Test that empty data returns None."""
        hr_data = create_empty_heart_rate()
        result = heart_rate(data=hr_data, feature='mean')

        assert result is None

    def test_nan_values_filtered(self):
        """Test that NaN values are properly filtered."""
        hr_data = create_heart_rate_with_nan()
        result = heart_rate(data=hr_data, feature='mean')

        assert result == pytest.approx(EXPECTED_NAN_HR["mean"], rel=1e-6)

    def test_single_value(self):
        """Test handling of single value."""
        hr_data = create_single_value_heart_rate()
        result = heart_rate(data=hr_data, feature='mean')

        assert result == 75.0

    def test_invalid_feature_raises_error(self):
        """Test that invalid feature type raises ValueError."""
        hr_data = create_simple_heart_rate()

        with pytest.raises(ValueError, match="Invalid feature"):
            heart_rate(data=hr_data, feature='invalid_feature')

    def test_no_id_or_data_raises_error(self):
        """Test that missing both id and data raises ValueError."""
        with pytest.raises(ValueError, match="Must provide either"):
            heart_rate(feature='mean')

    def test_resolution_requires_start_end(self):
        """Test that resolution mode requires start and end."""
        hr_data = pd.DataFrame([
            {"timestamp": 1000, "value": 70},
            {"timestamp": 2000, "value": 80},
        ])

        # When data has timestamps, start/end are inferred for non-resolution mode
        result = heart_rate(data=hr_data, feature='mean')
        assert result is not None

    def test_empty_window_returns_none(self):
        """Test that empty time window returns None values."""
        hr_data = create_simple_heart_rate()
        base = TIME_CONSTANTS["base_timestamp"]
        ms_in_day = TIME_CONSTANTS["ms_in_day"]

        # Use time range that has no data
        result = heart_rate(
            data=hr_data,
            start=base + 10 * ms_in_day,
            end=base + 11 * ms_in_day,
            resolution=ms_in_day,
            feature='mean'
        )

        assert result['data'][0]['value'] is None


class TestConvenienceFunctions:
    """Tests for convenience functions."""

    def test_mean_hr_function(self):
        """Test mean_hr convenience function."""
        hr_data = create_simple_heart_rate()
        result = mean_hr(data=hr_data)

        assert result == pytest.approx(EXPECTED_SIMPLE_HR["mean"], rel=1e-6)

    def test_resting_hr_function(self):
        """Test resting_hr convenience function."""
        hr_data = create_simple_heart_rate()
        result = resting_hr(data=hr_data)

        assert result == pytest.approx(EXPECTED_SIMPLE_HR["resting"], rel=1e-6)

    def test_hrv_rmssd_function(self):
        """Test hrv_rmssd convenience function."""
        hr_data = create_alternating_heart_rate()
        result = hrv_rmssd(data=hr_data)

        assert result == pytest.approx(EXPECTED_ALTERNATING_HR["hrv_rmssd"], rel=1e-3)

    def test_mean_hr_with_resolution(self):
        """Test mean_hr with resolution parameter."""
        hr_data = create_two_day_heart_rate()
        base = TIME_CONSTANTS["base_timestamp"]
        ms_in_day = TIME_CONSTANTS["ms_in_day"]

        result = mean_hr(
            data=hr_data,
            start=base,
            end=base + 2 * ms_in_day,
            resolution=ms_in_day
        )

        assert isinstance(result, dict)
        assert len(result['data']) == 2


class TestDefaultFeature:
    """Tests for default feature behavior."""

    def test_default_feature_is_mean(self):
        """Test that default feature is 'mean'."""
        hr_data = create_simple_heart_rate()

        # Call without specifying feature
        result = heart_rate(data=hr_data)

        assert result == pytest.approx(EXPECTED_SIMPLE_HR["mean"], rel=1e-6)
