"""
Tests for location features.

These tests use fixtures with known expected values to verify
the correctness of location feature implementations.
"""

import math

import pandas as pd
import pytest

from tests.fixtures.location_fixtures import (
    create_one_day_pattern,
    create_stationary_day,
    create_multi_location_day,
    EXPECTED_ONE_DAY,
    EXPECTED_STATIONARY,
    EXPECTED_MULTI_LOCATION,
    MS_IN_HOUR,
    HOME_LAT,
    HOME_LON,
    WORK_LAT,
    WORK_LON,
)

from lamp_toolkit.features.location.trips import trips
from lamp_toolkit.features.location.significant_locations import significant_locations
from lamp_toolkit.features.location.hometime import hometime
from lamp_toolkit.features.location.entropy import entropy
from lamp_toolkit.features.location.trip_distance import trip_distance
from lamp_toolkit.features.location.trip_duration import trip_duration


class TestTrips:
    """Tests for trip detection."""

    def test_one_day_pattern_trip_count(self):
        """Test that we detect the correct number of trips."""
        gps_data = create_one_day_pattern()
        result = trips(data=gps_data)

        assert isinstance(result, pd.DataFrame)
        assert len(result) == EXPECTED_ONE_DAY["num_trips"]

    def test_one_day_pattern_trip_distance(self):
        """Test that trip distances are approximately correct."""
        gps_data = create_one_day_pattern()
        result = trips(data=gps_data)

        total_distance = result["distance_km"].sum()
        expected_distance = EXPECTED_ONE_DAY["total_trip_distance_km"]

        # Allow 20% tolerance for distance calculation differences
        assert abs(total_distance - expected_distance) / expected_distance < 0.2

    def test_stationary_no_trips(self):
        """Test that stationary data produces no trips."""
        gps_data = create_stationary_day()
        result = trips(data=gps_data)

        assert isinstance(result, pd.DataFrame)
        assert len(result) == EXPECTED_STATIONARY["num_trips"]

    def test_trips_have_required_columns(self):
        """Test that trip output has all required columns."""
        gps_data = create_one_day_pattern()
        result = trips(data=gps_data)

        required_columns = ["start", "end", "distance_km", "duration_ms"]
        for col in required_columns:
            assert col in result.columns, f"Missing column: {col}"

    def test_trip_timestamps_valid(self):
        """Test that trip timestamps are valid (end > start)."""
        gps_data = create_one_day_pattern()
        result = trips(data=gps_data)

        for _, row in result.iterrows():
            assert row["end"] > row["start"]
            assert row["duration_ms"] == row["end"] - row["start"]

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = trips(data=pd.DataFrame())
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0


class TestSignificantLocations:
    """Tests for significant location clustering."""

    def test_one_day_location_count(self):
        """Test that we detect the correct number of significant locations."""
        gps_data = create_one_day_pattern()
        result = significant_locations(data=gps_data)

        assert isinstance(result, pd.DataFrame)
        assert len(result) == EXPECTED_ONE_DAY["num_significant_locations"]

    def test_one_day_home_is_rank_0(self):
        """Test that home (most time spent) is rank 0."""
        gps_data = create_one_day_pattern()
        result = significant_locations(data=gps_data)

        home_location = result[result["rank"] == 0].iloc[0]

        # Home coordinates should be close to our HOME_LAT/LON
        assert abs(home_location["latitude"] - HOME_LAT) < 0.01
        assert abs(home_location["longitude"] - HOME_LON) < 0.01

    def test_one_day_proportions(self):
        """Test that location proportions are approximately correct."""
        gps_data = create_one_day_pattern()
        result = significant_locations(data=gps_data)

        home = result[result["rank"] == 0].iloc[0]
        work = result[result["rank"] == 1].iloc[0]

        # Allow 10% tolerance
        assert abs(home["proportion"] - EXPECTED_ONE_DAY["home_proportion"]) < 0.1
        assert abs(work["proportion"] - EXPECTED_ONE_DAY["work_proportion"]) < 0.1

    def test_stationary_one_location(self):
        """Test that stationary data produces one location."""
        gps_data = create_stationary_day()
        result = significant_locations(data=gps_data)

        assert len(result) == EXPECTED_STATIONARY["num_significant_locations"]
        assert result.iloc[0]["proportion"] == pytest.approx(1.0, rel=0.05)

    def test_multi_location_count(self):
        """Test detection of multiple locations."""
        gps_data = create_multi_location_day()
        result = significant_locations(data=gps_data)

        assert len(result) == EXPECTED_MULTI_LOCATION["num_significant_locations"]

    def test_significant_locations_have_required_columns(self):
        """Test that output has all required columns."""
        gps_data = create_one_day_pattern()
        result = significant_locations(data=gps_data)

        required_columns = ["latitude", "longitude", "rank", "proportion", "duration_ms"]
        for col in required_columns:
            assert col in result.columns, f"Missing column: {col}"

    def test_proportions_sum_to_one(self):
        """Test that proportions sum to approximately 1."""
        gps_data = create_one_day_pattern()
        result = significant_locations(data=gps_data)

        total_proportion = result["proportion"].sum()
        assert total_proportion == pytest.approx(1.0, rel=0.05)

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = significant_locations(data=pd.DataFrame())
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0


class TestHometime:
    """Tests for hometime calculation."""

    def test_one_day_hometime(self):
        """Test hometime for typical day pattern."""
        gps_data = create_one_day_pattern()
        result = hometime(data=gps_data)

        expected_ms = EXPECTED_ONE_DAY["home_duration_ms"]

        # Allow 15% tolerance due to edge effects in time calculation
        assert abs(result - expected_ms) / expected_ms < 0.15

    def test_stationary_full_day_home(self):
        """Test hometime when at home all day."""
        gps_data = create_stationary_day()
        result = hometime(data=gps_data)

        expected_ms = EXPECTED_STATIONARY["home_duration_ms"]

        # Should be close to 24 hours
        assert abs(result - expected_ms) / expected_ms < 0.1

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = hometime(data=pd.DataFrame())
        assert result is None or result == 0


class TestEntropy:
    """Tests for location entropy calculation."""

    def test_one_day_entropy(self):
        """Test entropy for typical day with 2 locations."""
        gps_data = create_one_day_pattern()
        result = entropy(data=gps_data)

        expected = EXPECTED_ONE_DAY["entropy"]

        # Allow 15% tolerance
        assert abs(result - expected) / expected < 0.15

    def test_stationary_zero_entropy(self):
        """Test that single location has zero entropy."""
        gps_data = create_stationary_day()
        result = entropy(data=gps_data)

        assert result == pytest.approx(0.0, abs=0.05)

    def test_multi_location_higher_entropy(self):
        """Test that more locations means higher entropy."""
        one_day_gps = create_one_day_pattern()
        multi_loc_gps = create_multi_location_day()

        one_day_entropy = entropy(data=one_day_gps)
        multi_loc_entropy = entropy(data=multi_loc_gps)

        # More locations should mean higher entropy
        assert multi_loc_entropy > one_day_entropy

    def test_entropy_non_negative(self):
        """Test that entropy is never negative."""
        gps_data = create_one_day_pattern()
        result = entropy(data=gps_data)

        assert result >= 0

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = entropy(data=pd.DataFrame())
        assert result is None or result == 0


class TestTripDistance:
    """Tests for trip distance calculation."""

    def test_one_day_total_distance(self):
        """Test total trip distance for typical day."""
        gps_data = create_one_day_pattern()
        trips_data = trips(data=gps_data)
        result = trip_distance(data=gps_data)

        expected = EXPECTED_ONE_DAY["total_trip_distance_km"]
        # Allow 20% tolerance for GPS variation
        assert abs(result - expected) / expected < 0.20

    def test_stationary_no_distance(self):
        """Test that stationary day has no trip distance."""
        gps_data = create_stationary_day()
        trips_data = trips(data=gps_data)
        result = trip_distance(data=gps_data)

        assert result is None or result == 0

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = trip_distance(data=pd.DataFrame())
        assert result is None


class TestTripDuration:
    """Tests for trip duration calculation."""

    def test_one_day_total_duration(self):
        """Test total trip duration for typical day."""
        gps_data = create_one_day_pattern()
        trips_data = trips(data=gps_data)
        result = trip_duration(data=gps_data)

        # Expected: 2 trips of 15 minutes each = 30 minutes
        expected_ms = 30 * 60 * 1000  # 30 minutes in ms
        # Allow 50% tolerance due to trip detection variability
        assert abs(result - expected_ms) / expected_ms < 0.50

    def test_stationary_no_duration(self):
        """Test that stationary day has no trip duration."""
        gps_data = create_stationary_day()
        trips_data = trips(data=gps_data)
        result = trip_duration(data=gps_data)

        assert result is None or result == 0

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = trip_duration(data=pd.DataFrame())
        assert result is None
