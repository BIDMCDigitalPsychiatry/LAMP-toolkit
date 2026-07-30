"""
Data loaders for LAMP-toolkit.

Provides abstractions for loading data from various sources:
- LAMP API
- CSV files
- JSON files
- Parquet files
- Pandas DataFrames
"""

from abc import ABC, abstractmethod
from functools import reduce
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import pandas as pd

try:
    import LAMP

    LAMP_AVAILABLE = True
except ImportError:
    LAMP_AVAILABLE = False


class DataLoader(ABC):
    """
    Abstract base class for data loading backends.

    Use the class methods to create loaders from different sources:
    - `DataLoader.from_lamp()` - Load from LAMP API
    - `DataLoader.from_csv()` - Load from CSV file
    - `DataLoader.from_json()` - Load from JSON file
    - `DataLoader.from_parquet()` - Load from Parquet file
    - `DataLoader.from_dataframe()` - Wrap existing DataFrame
    """

    @abstractmethod
    def get_sensor_data(
        self,
        sensor: str,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """
        Load sensor data as a DataFrame.

        Parameters
        ----------
        sensor : str
            Sensor identifier (e.g., 'lamp.gps', 'lamp.accelerometer').
        start : int, optional
            Start timestamp in milliseconds.
        end : int, optional
            End timestamp in milliseconds.

        Returns
        -------
        pd.DataFrame
            Sensor event data with at minimum a 'timestamp' column.
        """
        pass

    @abstractmethod
    def get_activity_data(
        self,
        activity_spec: Optional[str] = None,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """
        Load activity event data as a DataFrame.

        Parameters
        ----------
        activity_spec : str, optional
            Activity spec to filter by (e.g., 'lamp.survey').
        start : int, optional
            Start timestamp in milliseconds.
        end : int, optional
            End timestamp in milliseconds.

        Returns
        -------
        pd.DataFrame
            Activity event data.
        """
        pass

    @classmethod
    def from_lamp(
        cls,
        participant_id: str,
        server: str = "api.lamp.digital",
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
    ) -> "LAMPLoader":
        """
        Create a loader from LAMP API.

        Parameters
        ----------
        participant_id : str
            LAMP participant ID.
        server : str, default="api.lamp.digital"
            LAMP API server address.
        access_key : str, optional
            LAMP access key. If not provided, uses existing connection.
        secret_key : str, optional
            LAMP secret key. If not provided, uses existing connection.

        Returns
        -------
        LAMPLoader
            Loader instance for the participant.

        Examples
        --------
        >>> loader = DataLoader.from_lamp('U1234567890')
        >>> gps_data = loader.get_sensor_data('lamp.gps', start=start_ms, end=end_ms)
        """
        return LAMPLoader(participant_id, server, access_key, secret_key)

    @classmethod
    def from_csv(
        cls,
        path: Union[str, Path],
        timestamp_col: str = "timestamp",
        sensor_col: Optional[str] = None,
    ) -> "CSVLoader":
        """
        Create a loader from CSV file.

        Parameters
        ----------
        path : str or Path
            Path to CSV file.
        timestamp_col : str, default="timestamp"
            Name of timestamp column.
        sensor_col : str, optional
            Name of column containing sensor type (for multi-sensor files).

        Returns
        -------
        CSVLoader
            Loader instance.

        Examples
        --------
        >>> loader = DataLoader.from_csv('gps_data.csv')
        >>> data = loader.get_sensor_data('lamp.gps')
        """
        return CSVLoader(path, timestamp_col, sensor_col)

    @classmethod
    def from_json(cls, path: Union[str, Path]) -> "JSONLoader":
        """
        Create a loader from JSON file.

        Parameters
        ----------
        path : str or Path
            Path to JSON file (array of sensor events).

        Returns
        -------
        JSONLoader
            Loader instance.
        """
        return JSONLoader(path)

    @classmethod
    def from_parquet(cls, path: Union[str, Path]) -> "ParquetLoader":
        """
        Create a loader from Parquet file.

        Parameters
        ----------
        path : str or Path
            Path to Parquet file.

        Returns
        -------
        ParquetLoader
            Loader instance.
        """
        return ParquetLoader(path)

    @classmethod
    def from_dataframe(cls, df: pd.DataFrame) -> "DataFrameLoader":
        """
        Create a loader from existing DataFrame.

        Parameters
        ----------
        df : pd.DataFrame
            DataFrame with sensor/activity data.

        Returns
        -------
        DataFrameLoader
            Loader instance.

        Examples
        --------
        >>> df = pd.read_csv('my_data.csv')
        >>> loader = DataLoader.from_dataframe(df)
        """
        return DataFrameLoader(df)


class LAMPLoader(DataLoader):
    """Load data from LAMP API."""

    def __init__(
        self,
        participant_id: str,
        server: str = "api.lamp.digital",
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
    ):
        if not LAMP_AVAILABLE:
            raise ImportError(
                "LAMP-core package is required for API access. "
                "Install with: pip install LAMP-core"
            )

        self.participant_id = participant_id

        if access_key and secret_key:
            LAMP.connect(access_key, secret_key, server)

    def get_sensor_data(
        self,
        sensor: str,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Load sensor data from LAMP API."""
        events = LAMP.SensorEvent.all_by_participant(
            self.participant_id,
            origin=sensor,
            _from=start,
            to=end,
        )["data"]

        if not events:
            return pd.DataFrame()

        # Flatten the data field into columns
        rows = []
        for event in events:
            row = {"timestamp": event.get("timestamp")}
            if "data" in event and isinstance(event["data"], dict):
                row.update(event["data"])
            rows.append(row)

        return pd.DataFrame(rows)

    def get_activity_data(
        self,
        activity_spec: Optional[str] = None,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Load activity event data from LAMP API."""
        events = LAMP.ActivityEvent.all_by_participant(
            self.participant_id,
            _from=start,
            to=end,
        )["data"]

        df = pd.DataFrame(events)

        if activity_spec and not df.empty:
            # Filter by activity spec
            activities = LAMP.Activity.all_by_participant(self.participant_id)["data"]
            activity_ids = {a["id"] for a in activities if a.get("spec") == activity_spec}
            df = df[df["activity"].isin(activity_ids)]

        return df


class CSVLoader(DataLoader):
    """Load data from CSV file."""

    def __init__(
        self,
        path: Union[str, Path],
        timestamp_col: str = "timestamp",
        sensor_col: Optional[str] = None,
    ):
        self.df = pd.read_csv(path)
        self.timestamp_col = timestamp_col
        self.sensor_col = sensor_col

    def get_sensor_data(
        self,
        sensor: str,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Load sensor data from CSV, optionally filtering by time range."""
        df = self.df.copy()

        # Filter by sensor type if column exists
        if self.sensor_col and self.sensor_col in df.columns:
            df = df[df[self.sensor_col] == sensor]

        # Filter by time range
        if start is not None:
            df = df[df[self.timestamp_col] >= start]
        if end is not None:
            df = df[df[self.timestamp_col] <= end]

        return df

    def get_activity_data(
        self,
        activity_spec: Optional[str] = None,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Load activity data from CSV."""
        return self.get_sensor_data(activity_spec or "", start, end)


class JSONLoader(DataLoader):
    """Load data from JSON file."""

    def __init__(self, path: Union[str, Path]):
        self.df = pd.read_json(path)

    def get_sensor_data(
        self,
        sensor: str,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Load sensor data from JSON."""
        df = self.df.copy()

        if start is not None and "timestamp" in df.columns:
            df = df[df["timestamp"] >= start]
        if end is not None and "timestamp" in df.columns:
            df = df[df["timestamp"] <= end]

        return df

    def get_activity_data(
        self,
        activity_spec: Optional[str] = None,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Load activity data from JSON."""
        return self.get_sensor_data(activity_spec or "", start, end)


class ParquetLoader(DataLoader):
    """Load data from Parquet file."""

    def __init__(self, path: Union[str, Path]):
        self.df = pd.read_parquet(path)

    def get_sensor_data(
        self,
        sensor: str,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Load sensor data from Parquet."""
        df = self.df.copy()

        if start is not None and "timestamp" in df.columns:
            df = df[df["timestamp"] >= start]
        if end is not None and "timestamp" in df.columns:
            df = df[df["timestamp"] <= end]

        return df

    def get_activity_data(
        self,
        activity_spec: Optional[str] = None,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Load activity data from Parquet."""
        return self.get_sensor_data(activity_spec or "", start, end)


class DataFrameLoader(DataLoader):
    """Wrap an existing DataFrame as a loader."""

    def __init__(self, df: pd.DataFrame):
        self.df = df

    def get_sensor_data(
        self,
        sensor: str,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Return the wrapped DataFrame, optionally filtered by time."""
        df = self.df.copy()

        if start is not None and "timestamp" in df.columns:
            df = df[df["timestamp"] >= start]
        if end is not None and "timestamp" in df.columns:
            df = df[df["timestamp"] <= end]

        return df

    def get_activity_data(
        self,
        activity_spec: Optional[str] = None,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> pd.DataFrame:
        """Return the wrapped DataFrame."""
        return self.get_sensor_data(activity_spec or "", start, end)


# Utility functions for ID resolution (matching cortex behavior)


def generate_ids(id_set: Union[str, List[str]]) -> List[str]:
    """
    Resolve researcher/study/participant IDs to a list of participant IDs.

    This function takes either a single ID or a list of IDs (which can be
    Researcher, Study, or Participant IDs) and returns a flat list of all
    associated participant IDs.

    Parameters
    ----------
    id_set : str or list of str
        A Researcher, Study, or Participant ID, or a list of any combination.

    Returns
    -------
    list of str
        List of participant IDs.

    Examples
    --------
    >>> # Single participant
    >>> generate_ids('U1234567890')
    ['U1234567890']

    >>> # Study ID -> all participants in study
    >>> generate_ids('study_abc123')
    ['U111', 'U222', 'U333']

    >>> # Researcher ID -> all participants across all studies
    >>> generate_ids('researcher_xyz')
    ['U111', 'U222', 'U333', 'U444']
    """
    if not LAMP_AVAILABLE:
        raise ImportError(
            "LAMP-core package is required for ID resolution. "
            "Install with: pip install LAMP-core"
        )

    if isinstance(id_set, str):
        parents = LAMP.Type.parent(id_set)["data"]

        # It's a participant (has Study as parent)
        if "Study" in parents:
            return [id_set]

        # It's a study (has Researcher as parent)
        if "Researcher" in parents:
            participants = LAMP.Participant.all_by_study(id_set)["data"]
            return [p["id"] for p in participants]

        # It's a researcher (no parent)
        if not parents:
            studies = LAMP.Study.all_by_researcher(id_set)["data"]
            participant_ids = []
            for study in studies:
                participants = LAMP.Participant.all_by_study(study["id"])["data"]
                participant_ids.extend([p["id"] for p in participants])
            return participant_ids

        return []

    if isinstance(id_set, list):
        # Recursively resolve each ID and combine
        combined = reduce(lambda acc, _id: acc + generate_ids(_id), id_set, [])
        return list(set(combined))  # Remove duplicates

    return []
