"""
Main entry point for running feature extraction.

This module provides the `run()` function which is designed to be
a near drop-in replacement for `cortex.run()`.
"""

import logging
import sys
import time
from typing import Any, Dict, List, Optional, Union

import pandas as pd

from lamp_toolkit.core.loaders import generate_ids
from lamp_toolkit.core.time_utils import MS_IN_DAY
from lamp_toolkit.core.sources import normalize_source, has_multiple_sources
from lamp_toolkit.core.data_fetchers import (
    fetch_gps,
    fetch_device_state,
    fetch_device_usage,
    fetch_telephony,
    fetch_steps,
    fetch_accelerometer,
    fetch_sleep,
    fetch_heart_rate,
    fetch_nearby_devices,
    fetch_messages,
)

# Import all feature functions
from lamp_toolkit.features.location import (
    hometime,
    entropy,
    trips,
    significant_locations,
    trip_distance,
    trip_duration,
)
from lamp_toolkit.features.screen import (
    screen_duration,
    screen_unlocks,
    screen_wakes,
    screen_active,
    inactive_duration,
    screen_unlock_duration,
)
from lamp_toolkit.features.communication import (
    call_number,
    call_duration,
    call_degree,
    text_number,
    text_degree,
)
from lamp_toolkit.features.health import (
    step_count,
    sleep_duration,
    battery_level,
    heart_rate,
)
from lamp_toolkit.features.motion import acc_jerk
from lamp_toolkit.features.device import (
    nearby_device_count,
)

# Configure logging
logging.basicConfig(
    stream=sys.stderr,
    level=logging.DEBUG,
    format="[%(levelname)s:%(module)s:%(funcName)s] %(message)s",
)
log = logging.getLogger("lamp_toolkit")


# Feature registry - maps feature names to function, params, and data fetcher
# fetcher: function to get raw data (for source-aware processing)
# has_source: whether the data has dynamic sources (e.g., bundle IDs from HealthKit/Health Connect)
# static_source: fixed source label for native phone sensors
#
# Source taxonomy:
#   - "native": Direct phone sensor APIs (GPS, accelerometer, screen state, telephony, etc.)
#   - "sensorkit": iOS SensorKit pre-aggregated data
#   - has_source=True: Dynamic sources from HealthKit/Health Connect (actual bundle IDs flow through)
FEATURE_REGISTRY: Dict[str, Dict[str, Any]] = {
    # Location features (native GPS sensor)
    "hometime": {
        "func": hometime,
        "params": {},
        "fetcher": fetch_gps,
        "has_source": False,
        "static_source": "native",
    },
    "entropy": {
        "func": entropy,
        "params": {},
        "fetcher": fetch_gps,
        "has_source": False,
        "static_source": "native",
    },
    "trips": {
        "func": trips,
        "params": {},
        "fetcher": fetch_gps,
        "has_source": False,
        "static_source": "native",
    },
    "significant_locations": {
        "func": significant_locations,
        "params": {},
        "fetcher": fetch_gps,
        "has_source": False,
        "static_source": "native",
    },
    "trip_distance": {
        "func": trip_distance,
        "params": {},
        "fetcher": fetch_gps,
        "has_source": False,
        "static_source": "native",
    },
    "trip_duration": {
        "func": trip_duration,
        "params": {},
        "fetcher": fetch_gps,
        "has_source": False,
        "static_source": "native",
    },
    # Screen features - native (individual screen state events from device APIs)
    "screen_duration": {
        "func": screen_duration,
        "params": {},
        "fetcher": fetch_device_state,
        "has_source": False,
        "static_source": "native",
    },
    "screen_unlocks": {
        "func": screen_unlocks,
        "params": {},
        "fetcher": fetch_device_state,
        "has_source": False,
        "static_source": "native",
    },
    "screen_active": {
        "func": screen_active,
        "params": {},
        "fetcher": fetch_device_state,
        "has_source": False,
        "static_source": "native",
    },
    "inactive_duration": {
        "func": inactive_duration,
        "params": {},
        "fetcher": fetch_device_state,
        "has_source": False,
        "static_source": "native",
    },
    # Screen features - SensorKit (pre-aggregated stats from iOS SensorKit)
    "screen_wakes": {
        "func": screen_wakes,
        "params": {},
        "fetcher": fetch_device_usage,
        "has_source": False,
        "static_source": "sensorkit",
    },
    "screen_unlock_duration": {
        "func": screen_unlock_duration,
        "params": {},
        "fetcher": fetch_device_usage,
        "has_source": False,
        "static_source": "sensorkit",
    },
    # Communication features - native telephony APIs
    # has_source=True allows for potential SensorKit telephony data which includes source
    "call_number": {
        "func": call_number,
        "params": {},
        "fetcher": fetch_telephony,
        "has_source": True,
    },
    "call_number_incoming": {
        "func": call_number,
        "params": {"direction": "incoming"},
        "fetcher": fetch_telephony,
        "has_source": True,
    },
    "call_number_outgoing": {
        "func": call_number,
        "params": {"direction": "outgoing"},
        "fetcher": fetch_telephony,
        "has_source": True,
    },
    "call_duration": {
        "func": call_duration,
        "params": {},
        "fetcher": fetch_telephony,
        "has_source": True,
    },
    "call_degree": {
        "func": call_degree,
        "params": {},
        "fetcher": fetch_telephony,
        "has_source": True,
    },
    # Communication features - native messaging APIs
    "text_number": {
        "func": text_number,
        "params": {},
        "fetcher": fetch_messages,
        "has_source": True,
    },
    "text_number_incoming": {
        "func": text_number,
        "params": {"direction": "incoming"},
        "fetcher": fetch_messages,
        "has_source": True,
    },
    "text_number_outgoing": {
        "func": text_number,
        "params": {"direction": "outgoing"},
        "fetcher": fetch_messages,
        "has_source": True,
    },
    "text_degree": {
        "func": text_degree,
        "params": {},
        "fetcher": fetch_messages,
        "has_source": True,
    },
    # Health features - dynamic sources from HealthKit/Health Connect
    # Bundle IDs (e.g., com.apple.health, com.fitbit.FitbitMobile) flow through as source
    "step_count": {"func": step_count, "params": {}, "fetcher": fetch_steps, "has_source": True},
    "sleep_duration": {
        "func": sleep_duration,
        "params": {},
        "fetcher": fetch_sleep,
        "has_source": True,
    },
    "battery_level": {
        "func": battery_level,
        "params": {},
        "fetcher": fetch_device_state,
        "has_source": False,
        "static_source": "native",
    },
    # Heart rate features - dynamic sources from HealthKit/Health Connect
    "heart_rate": {
        "func": heart_rate,
        "params": {"feature": "mean"},
        "fetcher": fetch_heart_rate,
        "has_source": True,
    },
    "mean_hr": {
        "func": heart_rate,
        "params": {"feature": "mean"},
        "fetcher": fetch_heart_rate,
        "has_source": True,
    },
    "min_hr": {
        "func": heart_rate,
        "params": {"feature": "min"},
        "fetcher": fetch_heart_rate,
        "has_source": True,
    },
    "max_hr": {
        "func": heart_rate,
        "params": {"feature": "max"},
        "fetcher": fetch_heart_rate,
        "has_source": True,
    },
    "std_hr": {
        "func": heart_rate,
        "params": {"feature": "std"},
        "fetcher": fetch_heart_rate,
        "has_source": True,
    },
    "median_hr": {
        "func": heart_rate,
        "params": {"feature": "median"},
        "fetcher": fetch_heart_rate,
        "has_source": True,
    },
    "resting_hr": {
        "func": heart_rate,
        "params": {"feature": "resting"},
        "fetcher": fetch_heart_rate,
        "has_source": True,
    },
    "hrv_rmssd": {
        "func": heart_rate,
        "params": {"feature": "hrv_rmssd"},
        "fetcher": fetch_heart_rate,
        "has_source": True,
    },
    # Motion features (native accelerometer sensor)
    "acc_jerk": {
        "func": acc_jerk,
        "params": {},
        "fetcher": fetch_accelerometer,
        "has_source": False,
        "static_source": "native",
    },
    # Device features (native Bluetooth sensor)
    "nearby_device_count": {
        "func": nearby_device_count,
        "params": {},
        "fetcher": fetch_nearby_devices,
        "has_source": False,
        "static_source": "native",
    },
}

# Features that require fetching large amounts of data (e.g., accelerometer)
# and are excluded from the default "all features" list to avoid timeouts.
# Users can still request these explicitly by name.
EXPENSIVE_FEATURES = {
    "acc_jerk",  # Requires full accelerometer data
    "inactive_duration",  # Requires full accelerometer data
}


def list_features(include_expensive: bool = False) -> List[str]:
    """
    List available feature names.

    Parameters
    ----------
    include_expensive : bool, default=False
        If True, includes features that require fetching large amounts
        of data (e.g., accelerometer-based features). These are excluded
        by default to avoid API timeouts.

    Returns
    -------
    list of str
        Names of registered features.
    """
    features = set(FEATURE_REGISTRY.keys())
    if not include_expensive:
        features = features - EXPENSIVE_FEATURES
    return sorted(features)


def _extract_feature_with_sources(
    participant: str,
    feature_name: str,
    feature_config: Dict[str, Any],
    start: int,
    end: int,
    resolution: int,
    user_params: Dict[str, Any],
) -> List[Dict]:
    """
    Extract a feature, splitting by source if multiple sources exist.

    Returns list of result dicts, each with 'source' field if applicable.
    """
    feature_func = feature_config["func"]
    fetcher = feature_config.get("fetcher")
    has_source = feature_config.get("has_source", False)
    static_source = feature_config.get("static_source")  # e.g., "sensorkit" or "lamp"
    default_params = feature_config["params"].copy()
    default_params.update(user_params)

    results = []

    # If feature has a static source (always from one known source), use that
    if static_source is not None:
        result = feature_func(
            id=participant,
            start=start,
            end=end,
            resolution=resolution,
            **default_params,
        )
        return _process_feature_result(result, participant, start, source=static_source)

    # If feature doesn't have multiple sources, just run normally
    if not has_source or fetcher is None:
        result = feature_func(
            id=participant,
            start=start,
            end=end,
            resolution=resolution,
            **default_params,
        )
        return _process_feature_result(result, participant, start, source=None)

    # Fetch raw data to check for sources
    try:
        raw_data = fetcher(participant, start, end)
    except Exception as e:
        log.warning(f"Could not fetch raw data for {feature_name}: {e}")
        # Fall back to normal extraction
        result = feature_func(
            id=participant,
            start=start,
            end=end,
            resolution=resolution,
            **default_params,
        )
        return _process_feature_result(result, participant, start, source=None)

    if raw_data.empty:
        return []

    # Check if source column exists and has multiple sources
    if "source" not in raw_data.columns:
        log.debug(f"{feature_name}: No 'source' column in raw data")
        # No source column, run normally
        result = feature_func(
            data=raw_data,
            start=start,
            end=end,
            resolution=resolution,
            **default_params,
        )
        return _process_feature_result(result, participant, start, source=None)

    # Get unique normalized sources
    raw_data["_normalized_source"] = raw_data["source"].apply(normalize_source)
    unique_sources = raw_data["_normalized_source"].dropna().unique().tolist()
    log.debug(f"{feature_name}: Found sources: {unique_sources}")

    # Filter out 'unknown' if there are other sources
    if len(unique_sources) > 1 and "unknown" in unique_sources:
        unique_sources = [s for s in unique_sources if s != "unknown"]

    # If only one source, run once but still track the source
    if len(unique_sources) == 1:
        source_name = unique_sources[0]
        result = feature_func(
            data=raw_data,
            start=start,
            end=end,
            resolution=resolution,
            **default_params,
        )
        # Still include source so it can be tracked
        return _process_feature_result(result, participant, start, source=source_name)

    if len(unique_sources) == 0:
        result = feature_func(
            data=raw_data,
            start=start,
            end=end,
            resolution=resolution,
            **default_params,
        )
        return _process_feature_result(result, participant, start, source=None)

    # Multiple sources - extract for each
    log.info(f"{feature_name}: Processing {len(unique_sources)} sources: {unique_sources}")
    for source_name in unique_sources:
        source_data = raw_data[raw_data["_normalized_source"] == source_name].copy()
        if source_data.empty:
            continue

        try:
            result = feature_func(
                data=source_data,
                start=start,
                end=end,
                resolution=resolution,
                **default_params,
            )
            source_results = _process_feature_result(result, participant, start, source=source_name)
            results.extend(source_results)
        except Exception as e:
            log.warning(f"Error extracting {feature_name} for source {source_name}: {e}")

    return results


def _process_feature_result(
    result: Any,
    participant: str,
    start: int,
    source: Optional[str],
) -> List[Dict]:
    """Process feature result into list of dicts with consistent structure."""
    results = []

    if result is None:
        return results

    if isinstance(result, dict) and "data" in result:
        # Windowed result
        for window in result["data"]:
            row = {
                "id": participant,
                "timestamp": window["timestamp"],
                "value": window["value"],
            }
            if source:
                row["source"] = source
            results.append(row)

    elif isinstance(result, (int, float)):
        # Single value
        row = {
            "id": participant,
            "timestamp": start,
            "value": result,
        }
        if source:
            row["source"] = source
        results.append(row)

    elif isinstance(result, pd.DataFrame):
        # DataFrame result (e.g., trips)
        if not result.empty:
            for row_dict in result.to_dict("records"):
                row_dict["id"] = participant
                if source:
                    row_dict["source"] = source
                results.append(row_dict)

    return results


def run_granular(
    id_or_set: Union[str, List[str]],
    features: Optional[List[str]] = None,
    feature_params: Optional[Dict[str, Dict[str, Any]]] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: int = MS_IN_DAY,
    path_to_save: str = "",
    print_logs: bool = False,
) -> Dict[str, pd.DataFrame]:
    """
    Extract features for one or more participants, returning separate DataFrames.

    Returns a dictionary with one DataFrame per feature. Each DataFrame includes
    a 'source' column when multiple data sources are detected (e.g., Apple Watch
    vs Fitbit for heart rate data).

    For most use cases, use run() instead which returns a single wide DataFrame.

    Parameters
    ----------
    id_or_set : str or list of str
        A single ID or list of IDs. Can be:
        - Participant ID (e.g., 'U1234567890')
        - Study ID (resolves to all participants in study)
        - Researcher ID (resolves to all participants across studies)
        - List of any combination of the above
    features : list of str, optional
        List of feature names to extract. Use list_features() to see available.
        If None, extracts ALL available features.
        Examples: ['hometime', 'entropy', 'mean_hr', 'step_count']
    feature_params : dict, optional
        Dictionary mapping feature names to parameter dicts.
        Example: {'sleep_duration': {'duration_type': 'in_sleep'}}
    start : int, optional
        Start timestamp in milliseconds. If None, defaults to 30 days ago.
    end : int, optional
        End timestamp in milliseconds. If None, uses current time.
    resolution : int, default=86400000
        Time window size in milliseconds (default: 1 day).
    path_to_save : str, default=""
        Directory to save results. If empty, results are only returned.
    print_logs : bool, default=False
        Whether to print verbose logging.

    Returns
    -------
    dict of pd.DataFrame
        Dictionary mapping feature names to DataFrames.
        Each DataFrame has columns: id, timestamp, datetime, value, [source]
        The 'source' column appears when multiple sources are detected.

    Examples
    --------
    >>> results = run_granular(
    ...     'U1234567890',
    ...     features=['mean_hr', 'step_count'],
    ...     start=1755820800000,
    ...     end=1759622400000
    ... )
    >>> print(results['mean_hr'])
    #    id       timestamp  source        value    datetime
    # 0  U123  1755820800000  apple_watch    72.5   2025-08-22
    # 1  U123  1755820800000  fitbit         71.8   2025-08-22
    """
    if not print_logs:
        log.setLevel(logging.WARNING)
    else:
        log.setLevel(logging.DEBUG)

    # Default to all features if none specified
    if features is None:
        features = list_features()
    elif not isinstance(features, list):
        raise TypeError("features must be a list of feature names")

    if feature_params is None:
        feature_params = {}

    # Validate features
    unknown_features = [f for f in features if f not in FEATURE_REGISTRY]
    if unknown_features:
        available = ", ".join(list_features())
        raise ValueError(
            f"Unknown features: {unknown_features}. " f"Available features: {available}"
        )

    # Resolve IDs to participant list
    log.info("Resolving IDs to participant list...")
    participants = generate_ids(id_or_set)

    if not participants:
        log.warning("No participants found for the provided ID(s)")
        return {f: pd.DataFrame() for f in features}

    log.info(f"Found {len(participants)} participant(s)")

    # Determine time range
    if end is None:
        end = int(time.time() * 1000)
    if start is None:
        start = end - (30 * MS_IN_DAY)

    log.info(f"Time range: {pd.to_datetime(start, unit='ms')} to {pd.to_datetime(end, unit='ms')}")

    # Initialize results
    results: Dict[str, List[Dict]] = {f: [] for f in features}

    # Track progress
    total_tasks = len(participants) * len(features)
    current_task = 0

    # Process each participant
    for participant in participants:
        log.info(f"Processing participant: {participant}")

        # Extract each feature
        for feature_name in features:
            current_task += 1

            log.info(f"Extracting {feature_name} for {participant}")

            try:
                feature_config = FEATURE_REGISTRY[feature_name]
                user_params = feature_params.get(feature_name, {})

                feature_results = _extract_feature_with_sources(
                    participant=participant,
                    feature_name=feature_name,
                    feature_config=feature_config,
                    start=start,
                    end=end,
                    resolution=resolution,
                    user_params=user_params,
                )

                if not feature_results:
                    log.warning(f"No data for {feature_name} from {participant}")
                else:
                    results[feature_name].extend(feature_results)

            except Exception as e:
                log.error(f"Error extracting {feature_name} for {participant}: {e}")
                if print_logs:
                    import traceback

                    traceback.print_exc()

            # Print progress
            if not print_logs:
                progress = current_task / total_tasks
                bar = "=" * int(20 * progress)
                sys.stdout.write(f"\r[{bar:<20}] {int(100 * progress)}%")
                sys.stdout.flush()

    if not print_logs:
        sys.stdout.write("\n")

    # Convert to DataFrames
    result_dfs: Dict[str, pd.DataFrame] = {}
    for feature_name in features:
        if results[feature_name]:
            df = pd.DataFrame(results[feature_name])
            if "timestamp" in df.columns:
                df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms")
            result_dfs[feature_name] = df
        else:
            result_dfs[feature_name] = pd.DataFrame()

    # Save if path specified
    if path_to_save:
        import os

        os.makedirs(path_to_save, exist_ok=True)
        for feature_name, df in result_dfs.items():
            if not df.empty:
                filepath = os.path.join(path_to_save, f"{feature_name}.csv")
                df.to_csv(filepath, index=False)
                log.info(f"Saved {feature_name} to {filepath}")

    return result_dfs


def run(
    id_or_set: Union[str, List[str]],
    features: Optional[List[str]] = None,
    feature_params: Optional[Dict[str, Dict[str, Any]]] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: int = MS_IN_DAY,
    path_to_save: str = "",
    print_logs: bool = False,
) -> pd.DataFrame:
    """
    Extract features for one or more participants.

    This is the main entry point for feature extraction. Returns a single
    wide-format DataFrame with one column per feature, ready for analysis.

    Parameters
    ----------
    id_or_set : str or list of str
        A single ID or list of IDs. Can be:
        - Participant ID (e.g., 'U1234567890')
        - Study ID (resolves to all participants in study)
        - Researcher ID (resolves to all participants across studies)
        - List of any combination of the above
    features : list of str, optional
        List of feature names to extract. Use list_features() to see available.
        If None, extracts ALL available features.
        Examples: ['hometime', 'entropy', 'mean_hr', 'step_count']
    feature_params : dict, optional
        Dictionary mapping feature names to parameter dicts.
        Example: {'sleep_duration': {'duration_type': 'in_sleep'}}
    start : int, optional
        Start timestamp in milliseconds. If None, defaults to 30 days ago.
    end : int, optional
        End timestamp in milliseconds. If None, uses current time.
    resolution : int, default=86400000
        Time window size in milliseconds (default: 1 day).
    path_to_save : str, default=""
        Path to save the result as CSV. If empty, results are only returned.
    print_logs : bool, default=False
        Whether to print verbose logging.

    Returns
    -------
    pd.DataFrame
        Wide-format DataFrame with columns:
        - id: Participant ID
        - timestamp: Window start timestamp (ms)
        - datetime: Window start as datetime
        - <feature_name>: One column per feature with the value
        - <feature_name>__<source>: When multiple data sources exist for a
          feature (e.g., Apple Watch and Fitbit for heart rate), each source
          gets its own column with the source name as a suffix.

    Examples
    --------
    >>> import LAMP
    >>> from lamp_toolkit.run import run, list_features
    >>> LAMP.connect()

    >>> # See available features
    >>> print(list_features())

    >>> # Extract features for a participant
    >>> df = run(
    ...     'U1234567890',
    ...     features=['hometime', 'entropy', 'mean_hr', 'step_count'],
    ...     start=1755820800000,
    ...     end=1759622400000
    ... )
    >>> print(df)
    #    id       timestamp    datetime    hometime  entropy  mean_hr  step_count
    # 0  U123  1755820800000  2025-08-22    72000000     1.23     72.5        8500
    # 1  U123  1755907200000  2025-08-23    68000000     1.45     74.1        6200

    >>> # With multiple sources (e.g., Apple Watch + Fitbit)
    >>> df = run('U123', features=['mean_hr'])
    >>> print(df)
    #    id       timestamp    datetime    mean_hr__apple_watch  mean_hr__fitbit
    # 0  U123  1755820800000  2025-08-22                   72.5             71.8
    # 1  U123  1755907200000  2025-08-23                   74.1             73.2

    >>> # Run for entire study
    >>> df = run('study_abc123', features=['screen_duration', 'step_count'])

    >>> # Save to CSV
    >>> df = run('U123', features=['mean_hr'], path_to_save='./results.csv')
    """
    # Default to all features if none specified
    if features is None:
        features = list_features()

    results = run_granular(
        id_or_set=id_or_set,
        features=features,
        feature_params=feature_params,
        start=start,
        end=end,
        resolution=resolution,
        print_logs=print_logs,
    )

    # Merge all features into one DataFrame
    merged = None
    all_feature_cols = []  # Track column names for ordering

    for feature_name, df in results.items():
        if df.empty:
            continue

        if "value" not in df.columns:
            continue

        # Check if this feature has source column (even if just one source)
        has_sources = "source" in df.columns and df["source"].notna().any()

        if has_sources:
            # Pivot to create source-suffixed columns
            # e.g., mean_hr__apple_watch, mean_hr__fitbit
            unique_sources = df["source"].dropna().unique()
            for source in unique_sources:
                source_df = df[df["source"] == source][["id", "timestamp", "value"]].copy()
                col_name = f"{feature_name}__{source}"
                source_df = source_df.rename(columns={"value": col_name})
                all_feature_cols.append(col_name)

                if merged is None:
                    merged = source_df
                else:
                    merged = merged.merge(source_df, on=["id", "timestamp"], how="outer")
        else:
            # Single source or no source - use simple feature name
            feature_df = df[["id", "timestamp", "value"]].copy()
            feature_df = feature_df.rename(columns={"value": feature_name})
            all_feature_cols.append(feature_name)

            if merged is None:
                merged = feature_df
            else:
                merged = merged.merge(feature_df, on=["id", "timestamp"], how="outer")

    if merged is None:
        return pd.DataFrame()

    # Add datetime column
    merged["datetime"] = pd.to_datetime(merged["timestamp"], unit="ms")

    # Reorder columns - keep feature columns in order they were added
    cols = ["id", "timestamp", "datetime"] + [c for c in all_feature_cols if c in merged.columns]
    merged = merged[cols].sort_values(["id", "timestamp"]).reset_index(drop=True)

    # Save if path specified
    if path_to_save:
        merged.to_csv(path_to_save, index=False)
        log.info(f"Saved results to {path_to_save}")

    return merged
