"""Tests for data loaders."""

import pandas as pd
import pytest

from lamp_toolkit.core.loaders import (
    DataLoader,
    DataFrameLoader,
    CSVLoader,
)


class TestDataFrameLoader:
    """Tests for DataFrameLoader."""

    def test_from_dataframe(self, sample_gps_data):
        """Test creating loader from DataFrame."""
        loader = DataLoader.from_dataframe(sample_gps_data)
        assert isinstance(loader, DataFrameLoader)

    def test_get_sensor_data(self, sample_gps_data):
        """Test getting sensor data from DataFrame loader."""
        loader = DataLoader.from_dataframe(sample_gps_data)
        data = loader.get_sensor_data("lamp.gps")

        assert isinstance(data, pd.DataFrame)
        assert len(data) == len(sample_gps_data)
        assert "timestamp" in data.columns
        assert "latitude" in data.columns
        assert "longitude" in data.columns

    def test_get_sensor_data_with_time_filter(self, sample_gps_data):
        """Test time filtering on DataFrame loader."""
        loader = DataLoader.from_dataframe(sample_gps_data)

        start = 1700000060000
        end = 1700000240000

        data = loader.get_sensor_data("lamp.gps", start=start, end=end)

        assert all(data["timestamp"] >= start)
        assert all(data["timestamp"] <= end)

    def test_get_sensor_data_empty_filter(self, sample_gps_data):
        """Test filtering that returns no data."""
        loader = DataLoader.from_dataframe(sample_gps_data)

        # Time range with no data
        data = loader.get_sensor_data("lamp.gps", start=1600000000000, end=1600000001000)

        assert isinstance(data, pd.DataFrame)
        assert len(data) == 0


class TestCSVLoader:
    """Tests for CSVLoader."""

    def test_from_csv(self, tmp_path, sample_gps_data):
        """Test creating loader from CSV file."""
        # Write sample data to CSV
        csv_path = tmp_path / "test_gps.csv"
        sample_gps_data.to_csv(csv_path, index=False)

        loader = DataLoader.from_csv(csv_path)
        assert isinstance(loader, CSVLoader)

    def test_get_sensor_data_from_csv(self, tmp_path, sample_gps_data):
        """Test getting sensor data from CSV loader."""
        csv_path = tmp_path / "test_gps.csv"
        sample_gps_data.to_csv(csv_path, index=False)

        loader = DataLoader.from_csv(csv_path)
        data = loader.get_sensor_data("lamp.gps")

        assert isinstance(data, pd.DataFrame)
        assert len(data) == len(sample_gps_data)


class TestDataLoaderInterface:
    """Tests for the DataLoader abstract interface."""

    def test_abstract_methods_exist(self):
        """Test that abstract methods are defined."""
        assert hasattr(DataLoader, "get_sensor_data")
        assert hasattr(DataLoader, "get_activity_data")

    def test_factory_methods_exist(self):
        """Test that factory methods are defined."""
        assert hasattr(DataLoader, "from_lamp")
        assert hasattr(DataLoader, "from_csv")
        assert hasattr(DataLoader, "from_json")
        assert hasattr(DataLoader, "from_parquet")
        assert hasattr(DataLoader, "from_dataframe")
