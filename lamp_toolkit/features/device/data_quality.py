"""
Data quality calculation.

Calculates the percentage of time bins that contain at least one data point.
"""

import numpy as np
import pandas as pd


def data_quality(
    sensor_data: pd.DataFrame,
    start: int,
    end: int,
    bin_size: int,
) -> float:
    """
    Calculate data quality as percentage of time coverage.

    Data quality is defined as the fraction of time bins that contain
    at least one data point. This is useful for assessing sensor
    data collection reliability.

    Parameters
    ----------
    sensor_data : pd.DataFrame
        Sensor data with at minimum a 'timestamp' column.
        Timestamps should be in milliseconds.
    start : int
        Start of the time window in milliseconds.
    end : int
        End of the time window in milliseconds.
    bin_size : int
        Size of each time bin in milliseconds.
        Common values:
        - 1000 (1 second) for accelerometer
        - 600000 (10 minutes) for GPS

    Returns
    -------
    float
        Data quality as a fraction between 0.0 and 1.0.
        Returns 0.0 if no data or empty input.
    """
    if sensor_data.empty:
        return 0.0

    if "timestamp" not in sensor_data.columns:
        return 0.0

    timestamps = sensor_data["timestamp"].to_numpy()

    if len(timestamps) == 0:
        return 0.0

    # Count bins with at least one data point
    bins_with_data = 0
    total_bins = 0

    for bin_start in range(start, end, bin_size):
        bin_end = bin_start + bin_size
        # Check if any timestamp falls within this bin
        if np.any((timestamps >= bin_start) & (timestamps < bin_end)):
            bins_with_data += 1
        total_bins += 1

    if total_bins == 0:
        return 0.0

    return bins_with_data / total_bins
