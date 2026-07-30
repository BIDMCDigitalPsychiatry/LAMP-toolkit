"""
Location test fixtures with known expected values.

These fixtures provide GPS data with manually calculated expected outcomes
for testing location features (trips, significant_locations, hometime, entropy).

Test Scenario: One Day Pattern
==============================
A participant's typical day:
- 6 hours at Home (Location A): 42.3601, -71.0589
- 15 minutes traveling to Work (~7 km, ~28 km/h)
- 8 hours at Work (Location B): 42.4000, -71.0000
- 15 minutes traveling home
- 9.5 hours at Home again

Locations are ~7 km apart (calculated via haversine).

Expected Results:
- significant_locations: 2 clusters (Home=rank 0, Work=rank 1)
- hometime: 15.5 hours at home = 55,800,000 ms
- Home proportion: 15.5/23.5 = 0.660 (excluding 0.5h travel time)
- Work proportion: 8/23.5 = 0.340
- entropy: -sum(p * ln(p)) = 0.642
- trips: 2 trips (home->work, work->home), ~7 km each
"""

import math
from typing import List, Dict, Any

import pandas as pd

# Constants
MS_IN_MINUTE = 60 * 1000
MS_IN_HOUR = 60 * MS_IN_MINUTE
MS_IN_DAY = 24 * MS_IN_HOUR

# Base timestamp: midnight on a test day
BASE_TIMESTAMP = 1700006400000  # 2023-11-15 00:00:00 UTC

# Location coordinates
HOME_LAT = 42.3601
HOME_LON = -71.0589
WORK_LAT = 42.4000
WORK_LON = -71.0000

# Distance between home and work (haversine): ~7 km
HOME_WORK_DISTANCE_KM = 6.8


def _generate_stationary_points(
    start_time: int,
    duration_hours: float,
    lat: float,
    lon: float,
    interval_minutes: int = 10,
    accuracy: float = 10.0,
) -> List[Dict[str, Any]]:
    """Generate GPS points for stationary period at a location."""
    points = []
    interval_ms = interval_minutes * MS_IN_MINUTE
    duration_ms = int(duration_hours * MS_IN_HOUR)

    current_time = start_time
    while current_time < start_time + duration_ms:
        points.append(
            {
                "timestamp": current_time,
                "latitude": lat,
                "longitude": lon,
                "accuracy": accuracy,
            }
        )
        current_time += interval_ms

    return points


def _generate_travel_points(
    start_time: int,
    duration_minutes: float,
    start_lat: float,
    start_lon: float,
    end_lat: float,
    end_lon: float,
    num_points: int = 4,
    accuracy: float = 15.0,
    seed: int = 0,
) -> List[Dict[str, Any]]:
    """Generate GPS points for travel between two locations.

    Uses num_points instead of interval to control point count directly.
    Adds small random variations to simulate real GPS jitter, ensuring
    that forward and return trips don't create identical intermediate
    clusters.

    Parameters
    ----------
    seed : int
        Random seed for reproducible jitter. Use different seeds for
        different trips to ensure intermediate points don't cluster.
    """
    import random

    rng = random.Random(seed)

    points = []
    duration_ms = int(duration_minutes * MS_IN_MINUTE)

    for i in range(num_points):
        fraction = i / (num_points - 1) if num_points > 1 else 0

        # Add jitter to intermediate points (not start/end)
        # ~0.001 degrees is about 111 meters - enough to shift rounded coords
        jitter_lat = 0.0
        jitter_lon = 0.0
        if 0 < fraction < 1:
            jitter_lat = rng.uniform(-0.001, 0.001)
            jitter_lon = rng.uniform(-0.001, 0.001)

        points.append(
            {
                "timestamp": start_time + int(fraction * duration_ms),
                "latitude": start_lat + fraction * (end_lat - start_lat) + jitter_lat,
                "longitude": start_lon + fraction * (end_lon - start_lon) + jitter_lon,
                "accuracy": accuracy,
            }
        )

    return points


def create_one_day_pattern() -> pd.DataFrame:
    """
    Create GPS data for a typical one-day pattern.

    Timeline:
    - Hours 0-6: At home (6 hours)
    - Hours 6-6.25: Traveling to work (15 minutes, ~7km at ~28 km/h)
    - Hours 6.25-14.25: At work (8 hours)
    - Hours 14.25-14.5: Traveling home (15 minutes)
    - Hours 14.5-24: At home (9.5 hours)

    Returns
    -------
    pd.DataFrame
        GPS data with columns: timestamp, latitude, longitude, accuracy
    """
    all_points = []

    # Morning at home (hours 0-6)
    all_points.extend(
        _generate_stationary_points(
            start_time=BASE_TIMESTAMP,
            duration_hours=6,
            lat=HOME_LAT,
            lon=HOME_LON,
        )
    )

    # Travel to work (15 minutes starting at hour 6)
    # 4 points with jitter to simulate real GPS variation
    # Distance ~7km, speed ~28 km/h
    all_points.extend(
        _generate_travel_points(
            start_time=BASE_TIMESTAMP + 6 * MS_IN_HOUR,
            duration_minutes=15,
            start_lat=HOME_LAT,
            start_lon=HOME_LON,
            end_lat=WORK_LAT,
            end_lon=WORK_LON,
            num_points=4,
            seed=1,  # Different seed than return trip
        )
    )

    # At work (8 hours, starting at 6.25h = 6h 15min)
    all_points.extend(
        _generate_stationary_points(
            start_time=BASE_TIMESTAMP + int(6.25 * MS_IN_HOUR),
            duration_hours=8,
            lat=WORK_LAT,
            lon=WORK_LON,
        )
    )

    # Travel home (15 minutes starting at hour 14.25)
    all_points.extend(
        _generate_travel_points(
            start_time=BASE_TIMESTAMP + int(14.25 * MS_IN_HOUR),
            duration_minutes=15,
            start_lat=WORK_LAT,
            start_lon=WORK_LON,
            end_lat=HOME_LAT,
            end_lon=HOME_LON,
            num_points=4,
            seed=2,  # Different seed than forward trip
        )
    )

    # Evening at home (9.5 hours, starting at 14.5h)
    all_points.extend(
        _generate_stationary_points(
            start_time=BASE_TIMESTAMP + int(14.5 * MS_IN_HOUR),
            duration_hours=9.5,
            lat=HOME_LAT,
            lon=HOME_LON,
        )
    )

    df = pd.DataFrame(all_points)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def create_stationary_day() -> pd.DataFrame:
    """
    Create GPS data for a day spent entirely at home.

    Expected results:
    - 1 significant location
    - hometime: 24 hours
    - entropy: 0 (only one location)
    - trips: 0
    """
    points = _generate_stationary_points(
        start_time=BASE_TIMESTAMP,
        duration_hours=24,
        lat=HOME_LAT,
        lon=HOME_LON,
    )
    return pd.DataFrame(points)


def create_multi_location_day() -> pd.DataFrame:
    """
    Create GPS data for a day with visits to 3 locations.

    Timeline:
    - Hours 0-8: At home (8 hours)
    - Hours 8-8.25: Travel to coffee shop (15 min, ~2km)
    - Hours 8.25-10: At coffee shop (1.75 hours)
    - Hours 10-10.25: Travel to work (15 min, ~5km)
    - Hours 10.25-17: At work (6.75 hours)
    - Hours 17-17.25: Travel home (15 min, ~7km)
    - Hours 17.25-24: At home (6.75 hours)

    Locations:
    - Home: 42.3601, -71.0589 (14.75 hours total)
    - Coffee: 42.3750, -71.0400 (1.75 hours)
    - Work: 42.4000, -71.0000 (6.75 hours)

    Proportions (excluding 0.75 hours travel = 23.25h stationary):
    - Home: 14.75/23.25 = 0.634
    - Work: 6.75/23.25 = 0.290
    - Coffee: 1.75/23.25 = 0.075

    Entropy = -(0.634*ln(0.634) + 0.290*ln(0.290) + 0.075*ln(0.075))
           = -(0.634*-0.456 + 0.290*-1.238 + 0.075*-2.590)
           = -(-0.289 - 0.359 - 0.194)
           = 0.842
    """
    COFFEE_LAT = 42.3750
    COFFEE_LON = -71.0400

    all_points = []

    # Morning at home (hours 0-8)
    all_points.extend(
        _generate_stationary_points(
            start_time=BASE_TIMESTAMP,
            duration_hours=8,
            lat=HOME_LAT,
            lon=HOME_LON,
        )
    )

    # Travel to coffee (15 min starting at hour 8)
    all_points.extend(
        _generate_travel_points(
            start_time=BASE_TIMESTAMP + 8 * MS_IN_HOUR,
            duration_minutes=15,
            start_lat=HOME_LAT,
            start_lon=HOME_LON,
            end_lat=COFFEE_LAT,
            end_lon=COFFEE_LON,
            num_points=4,
            seed=10,
        )
    )

    # At coffee shop (1.75 hours starting at 8.25h)
    all_points.extend(
        _generate_stationary_points(
            start_time=BASE_TIMESTAMP + int(8.25 * MS_IN_HOUR),
            duration_hours=1.75,
            lat=COFFEE_LAT,
            lon=COFFEE_LON,
        )
    )

    # Travel to work (15 min starting at hour 10)
    all_points.extend(
        _generate_travel_points(
            start_time=BASE_TIMESTAMP + 10 * MS_IN_HOUR,
            duration_minutes=15,
            start_lat=COFFEE_LAT,
            start_lon=COFFEE_LON,
            end_lat=WORK_LAT,
            end_lon=WORK_LON,
            num_points=4,
            seed=11,
        )
    )

    # At work (6.75 hours starting at 10.25h)
    all_points.extend(
        _generate_stationary_points(
            start_time=BASE_TIMESTAMP + int(10.25 * MS_IN_HOUR),
            duration_hours=6.75,
            lat=WORK_LAT,
            lon=WORK_LON,
        )
    )

    # Travel home (15 min starting at hour 17)
    all_points.extend(
        _generate_travel_points(
            start_time=BASE_TIMESTAMP + 17 * MS_IN_HOUR,
            duration_minutes=15,
            start_lat=WORK_LAT,
            start_lon=WORK_LON,
            end_lat=HOME_LAT,
            end_lon=HOME_LON,
            num_points=4,
            seed=12,
        )
    )

    # Evening at home (6.75 hours starting at 17.25h)
    all_points.extend(
        _generate_stationary_points(
            start_time=BASE_TIMESTAMP + int(17.25 * MS_IN_HOUR),
            duration_hours=6.75,
            lat=HOME_LAT,
            lon=HOME_LON,
        )
    )

    df = pd.DataFrame(all_points)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


# Expected values for tests
EXPECTED_ONE_DAY = {
    "num_significant_locations": 2,
    "home_duration_ms": int(15.5 * MS_IN_HOUR),  # 15.5 hours at home
    "work_duration_ms": 8 * MS_IN_HOUR,  # 8 hours at work
    "home_proportion": 15.5 / 23.5,  # ~0.660 (excluding travel)
    "work_proportion": 8 / 23.5,  # ~0.340
    "entropy": 0.642,  # -sum(p * ln(p))
    "num_trips": 2,
    "total_trip_distance_km": 2 * HOME_WORK_DISTANCE_KM,  # ~13.6 km
}

EXPECTED_STATIONARY = {
    "num_significant_locations": 1,
    "home_duration_ms": 24 * MS_IN_HOUR,
    "home_proportion": 1.0,
    "entropy": 0.0,  # Only one location
    "num_trips": 0,
}

EXPECTED_MULTI_LOCATION = {
    "num_significant_locations": 3,
    "home_duration_ms": int(14.75 * MS_IN_HOUR),
    "entropy": 0.842,
    "num_trips": 3,  # home->coffee, coffee->work, work->home
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate haversine distance in kilometers.

    This is the same formula used in the features, provided here for
    test verification.
    """
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))

    return 6371 * c  # Earth radius in km


# Verify our distance calculation
_calculated_dist = haversine_km(HOME_LAT, HOME_LON, WORK_LAT, WORK_LON)
assert (
    abs(_calculated_dist - HOME_WORK_DISTANCE_KM) < 0.5
), f"Expected ~{HOME_WORK_DISTANCE_KM} km, got {_calculated_dist} km"
