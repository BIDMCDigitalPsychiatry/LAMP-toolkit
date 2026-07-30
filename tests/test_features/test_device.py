"""
Tests for device features.

These tests use fixtures with known expected values to verify
the correctness of device feature implementations.
"""

import pandas as pd
import pytest

from tests.fixtures.device_fixtures import (
    create_typical_nearby_devices,
    create_no_nearby_devices,
    create_typical_device_usage,
    create_no_device_usage,
    create_regular_sensor_data,
    create_sparse_sensor_data,
    create_no_sensor_data,
    EXPECTED_NEARBY_DEVICES,
    EXPECTED_DEVICE_USAGE,
    EXPECTED_DATA_QUALITY,
    BASE_TIMESTAMP,
    MS_IN_HOUR,
)

from lamp_toolkit.features.device.nearby_device_count import nearby_device_count
from lamp_toolkit.features.device.app_time import app_time
from lamp_toolkit.features.device.data_quality import data_quality


class TestNearbyDeviceCount:
    """Tests for nearby device counting."""

    def test_typical_bluetooth_count(self):
        """Test unique Bluetooth device count."""
        devices = create_typical_nearby_devices()
        result = nearby_device_count(data=devices)

        assert result == EXPECTED_NEARBY_DEVICES["unique_bluetooth"]

    def test_no_devices_returns_none(self):
        """Test that no devices returns None."""
        devices = create_no_nearby_devices()
        result = nearby_device_count(data=devices)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = nearby_device_count(data=pd.DataFrame())
        assert result is None


class TestAppTime:
    """Tests for app usage time calculation."""

    def test_all_categories(self):
        """Test total app time across all categories."""
        usage = create_typical_device_usage()
        result = app_time(data=usage, category="all")

        assert result == EXPECTED_DEVICE_USAGE["all_categories_ms"]

    def test_social_category(self):
        """Test social networking app time."""
        usage = create_typical_device_usage()
        result = app_time(data=usage, category="social")

        assert result == EXPECTED_DEVICE_USAGE["social_ms"]

    def test_entertainment_category(self):
        """Test entertainment app time."""
        usage = create_typical_device_usage()
        result = app_time(data=usage, category="entertainment")

        assert result == EXPECTED_DEVICE_USAGE["entertainment_ms"]

    def test_productivity_category(self):
        """Test productivity app time."""
        usage = create_typical_device_usage()
        result = app_time(data=usage, category="productivity")

        assert result == EXPECTED_DEVICE_USAGE["productivity_ms"]

    def test_games_category(self):
        """Test games app time."""
        usage = create_typical_device_usage()
        result = app_time(data=usage, category="games")

        assert result == EXPECTED_DEVICE_USAGE["games_ms"]

    def test_no_usage_returns_none(self):
        """Test that no usage data returns None."""
        usage = create_no_device_usage()
        result = app_time(data=usage)

        assert result is None

    def test_invalid_category_raises_error(self):
        """Test that invalid category raises error."""
        usage = create_typical_device_usage()
        with pytest.raises(ValueError):
            app_time(data=usage, category="invalid_category")

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = app_time(data=pd.DataFrame())
        assert result is None


class TestDataQuality:
    """Tests for data quality calculation."""

    def test_regular_data_full_coverage(self):
        """Test data quality with regular intervals (100% coverage)."""
        data = create_regular_sensor_data()
        start = BASE_TIMESTAMP
        end = BASE_TIMESTAMP + MS_IN_HOUR
        result = data_quality(data, start=start, end=end, bin_size=10 * 60 * 1000)

        assert result == pytest.approx(EXPECTED_DATA_QUALITY["regular_quality"])

    def test_sparse_data_partial_coverage(self):
        """Test data quality with sparse data (50% coverage)."""
        data = create_sparse_sensor_data()
        start = BASE_TIMESTAMP
        end = BASE_TIMESTAMP + MS_IN_HOUR
        result = data_quality(data, start=start, end=end, bin_size=10 * 60 * 1000)

        assert result == pytest.approx(EXPECTED_DATA_QUALITY["sparse_quality"])

    def test_no_data_zero_quality(self):
        """Test that no data returns 0 quality."""
        data = create_no_sensor_data()
        start = BASE_TIMESTAMP
        end = BASE_TIMESTAMP + MS_IN_HOUR
        result = data_quality(data, start=start, end=end, bin_size=10 * 60 * 1000)

        assert result == 0.0

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        start = BASE_TIMESTAMP
        end = BASE_TIMESTAMP + MS_IN_HOUR
        result = data_quality(pd.DataFrame(), start=start, end=end, bin_size=10 * 60 * 1000)
        assert result == 0.0
