"""
Geographic validation for GPS data.

Validates GPS coordinates against geographic boundaries (e.g., US, continental US).
Useful for detecting data quality issues or participant location changes.
"""

import math
import pandas as pd
from typing import List, Dict, Optional


# Pre-defined geographic boundaries
BOUNDARIES = {
    'US': {
        'lat_min': 24.396308,   # Southern tip of Florida
        'lat_max': 49.384358,   # Northern border with Canada
        'lon_min': -125.0,      # Western coast
        'lon_max': -66.93457    # Eastern coast
    },
    'US_continental': {
        'lat_min': 24.396308,
        'lat_max': 49.384358,
        'lon_min': -125.0,
        'lon_max': -66.93457
    },
    'US_alaska': {
        'lat_min': 51.214183,
        'lat_max': 71.365162,
        'lon_min': -179.148909,
        'lon_max': -129.979511
    },
    'US_hawaii': {
        'lat_min': 18.91,
        'lat_max': 28.5,
        'lon_min': -178.3,
        'lon_max': -154.8
    },
    'US_expanded': {  # Includes Alaska, Hawaii, territories
        'lat_min': 18.0,
        'lat_max': 72.0,
        'lon_min': -180.0,
        'lon_max': -65.0
    }
}


def validate_gps_in_bounds(
    gps_data: pd.DataFrame,
    bounds: str = 'US',
    custom_bounds: Optional[Dict[str, float]] = None,
    lat_col: str = 'latitude',
    lon_col: str = 'longitude'
) -> Dict:
    """
    Validate GPS coordinates are within geographic boundaries.

    Parameters
    ----------
    gps_data : pd.DataFrame
        GPS data with latitude and longitude columns
    bounds : str, default='US'
        Pre-defined boundary name: 'US', 'US_continental', 'US_alaska',
        'US_hawaii', 'US_expanded'
    custom_bounds : dict or None, optional
        Custom boundary dict with keys: lat_min, lat_max, lon_min, lon_max
    lat_col : str, default='latitude'
        Name of latitude column
    lon_col : str, default='longitude'
        Name of longitude column

    Returns
    -------
    dict
        Results with keys:
        - total_gps_points
        - points_in_bounds
        - points_out_of_bounds
        - pct_in_bounds
        - out_of_bounds_coordinates (list of dicts)
    """
    # Get boundary definition
    if custom_bounds:
        boundary = custom_bounds
    elif bounds in BOUNDARIES:
        boundary = BOUNDARIES[bounds]
    else:
        raise ValueError(f"Unknown boundary: {bounds}. Use one of {list(BOUNDARIES.keys())}")

    # Initialize result
    result = {
        'total_gps_points': 0,
        'points_in_bounds': 0,
        'points_out_of_bounds': 0,
        'pct_in_bounds': None,
        'out_of_bounds_coordinates': []
    }

    if gps_data.empty:
        return result

    if lat_col not in gps_data.columns or lon_col not in gps_data.columns:
        return result

    # Filter out invalid coordinates
    valid_gps = gps_data[
        gps_data[lat_col].notna() &
        gps_data[lon_col].notna()
    ].copy()

    result['total_gps_points'] = len(valid_gps)

    if valid_gps.empty:
        return result

    # Check bounds for each point
    in_bounds_mask = (
        (valid_gps[lat_col] >= boundary['lat_min']) &
        (valid_gps[lat_col] <= boundary['lat_max']) &
        (valid_gps[lon_col] >= boundary['lon_min']) &
        (valid_gps[lon_col] <= boundary['lon_max'])
    )

    result['points_in_bounds'] = in_bounds_mask.sum()
    result['points_out_of_bounds'] = (~in_bounds_mask).sum()

    # Get out of bounds coordinates
    out_of_bounds = valid_gps[~in_bounds_mask]
    if not out_of_bounds.empty:
        result['out_of_bounds_coordinates'] = out_of_bounds[[lat_col, lon_col]].to_dict('records')
        if 'timestamp' in out_of_bounds.columns:
            for i, row in enumerate(out_of_bounds.itertuples()):
                if hasattr(row, 'timestamp'):
                    result['out_of_bounds_coordinates'][i]['timestamp'] = row.timestamp

    # Calculate percentage
    if result['total_gps_points'] > 0:
        result['pct_in_bounds'] = result['points_in_bounds'] / result['total_gps_points']

    return result


def get_gps_coordinate_range(
    gps_data: pd.DataFrame,
    lat_col: str = 'latitude',
    lon_col: str = 'longitude'
) -> Optional[Dict]:
    """
    Get the geographic range of GPS coordinates.

    Parameters
    ----------
    gps_data : pd.DataFrame
        GPS data with latitude and longitude columns
    lat_col : str, default='latitude'
        Name of latitude column
    lon_col : str, default='longitude'
        Name of longitude column

    Returns
    -------
    dict or None
        Geographic range with keys:
        - lat_min, lat_max, lon_min, lon_max
        - lat_range, lon_range
        - center_lat, center_lon
        - num_points
    """
    if gps_data.empty:
        return None

    if lat_col not in gps_data.columns or lon_col not in gps_data.columns:
        return None

    # Filter valid coordinates
    valid_gps = gps_data[
        gps_data[lat_col].notna() &
        gps_data[lon_col].notna()
    ]

    if valid_gps.empty:
        return None

    lat_min = valid_gps[lat_col].min()
    lat_max = valid_gps[lat_col].max()
    lon_min = valid_gps[lon_col].min()
    lon_max = valid_gps[lon_col].max()

    return {
        'lat_min': lat_min,
        'lat_max': lat_max,
        'lon_min': lon_min,
        'lon_max': lon_max,
        'lat_range': lat_max - lat_min,
        'lon_range': lon_max - lon_min,
        'center_lat': (lat_min + lat_max) / 2,
        'center_lon': (lon_min + lon_max) / 2,
        'num_points': len(valid_gps)
    }


def detect_gps_outliers(
    gps_data: pd.DataFrame,
    std_threshold: float = 3.0,
    lat_col: str = 'latitude',
    lon_col: str = 'longitude'
) -> pd.DataFrame:
    """
    Detect GPS outliers using standard deviation method.

    Identifies GPS points that are > N standard deviations from mean.

    Parameters
    ----------
    gps_data : pd.DataFrame
        GPS data with latitude and longitude columns
    std_threshold : float, default=3.0
        Number of standard deviations for outlier detection
    lat_col : str, default='latitude'
        Name of latitude column
    lon_col : str, default='longitude'
        Name of longitude column

    Returns
    -------
    pd.DataFrame
        DataFrame with outlier GPS points including z-scores
    """
    if gps_data.empty:
        return pd.DataFrame()

    if lat_col not in gps_data.columns or lon_col not in gps_data.columns:
        return pd.DataFrame()

    # Filter valid coordinates
    df = gps_data[
        gps_data[lat_col].notna() &
        gps_data[lon_col].notna()
    ].copy()

    if df.empty or len(df) < 3:  # Need at least 3 points for std
        return pd.DataFrame()

    # Calculate mean and std
    lat_mean = df[lat_col].mean()
    lat_std = df[lat_col].std()
    lon_mean = df[lon_col].mean()
    lon_std = df[lon_col].std()

    # Handle zero std (all same location)
    if lat_std == 0:
        lat_std = 1
    if lon_std == 0:
        lon_std = 1

    # Calculate z-scores
    df['lat_z_score'] = abs((df[lat_col] - lat_mean) / lat_std)
    df['lon_z_score'] = abs((df[lon_col] - lon_mean) / lon_std)

    # Mark as outlier if either coordinate exceeds threshold
    df['is_outlier'] = (df['lat_z_score'] > std_threshold) | (df['lon_z_score'] > std_threshold)

    # Return only outliers
    outliers = df[df['is_outlier']].copy()

    return outliers


def calculate_gps_mobility_range(
    gps_data: pd.DataFrame,
    lat_col: str = 'latitude',
    lon_col: str = 'longitude'
) -> Optional[Dict]:
    """
    Calculate mobility range in kilometers.

    Estimates how far participant travels based on GPS range.

    Parameters
    ----------
    gps_data : pd.DataFrame
        GPS data with latitude and longitude columns
    lat_col : str, default='latitude'
        Name of latitude column
    lon_col : str, default='longitude'
        Name of longitude column

    Returns
    -------
    dict or None
        Mobility metrics including approximate range in km
    """
    gps_range = get_gps_coordinate_range(gps_data, lat_col, lon_col)

    if not gps_range:
        return None

    # Rough conversion: 1 degree latitude ≈ 111 km
    # 1 degree longitude varies by latitude, using center_lat for approximation
    lat_range_km = gps_range['lat_range'] * 111
    lon_range_km = gps_range['lon_range'] * 111 * math.cos(math.radians(gps_range['center_lat']))

    # Diagonal distance as approximate mobility range
    approx_range_km = math.sqrt(lat_range_km**2 + lon_range_km**2)

    return {
        'lat_range_degrees': gps_range['lat_range'],
        'lon_range_degrees': gps_range['lon_range'],
        'lat_range_km': lat_range_km,
        'lon_range_km': lon_range_km,
        'approx_range_km': approx_range_km,
        'center_lat': gps_range['center_lat'],
        'center_lon': gps_range['center_lon'],
        'num_gps_points': gps_range['num_points']
    }
