"""
Screen active bout detection from device_state data.

Detects periods when the screen is actively being used (on and unlocked),
returning bout start/end times and durations.
"""

from typing import Optional, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_device_state


# Device state values
SCREEN_ON = 0
SCREEN_OFF = 1
LOCKED = 2
UNLOCKED = 3

# Default thresholds
DEFAULT_DURATION_THRESHOLD_MS = 2 * 60 * 60 * 1000  # 2 hours max bout
DEFAULT_MIN_GAP_MS = 1000  # 1 second - ignore events closer than this


def _compute_screen_active_single(
    device_state_data: pd.DataFrame,
    duration_threshold: int = DEFAULT_DURATION_THRESHOLD_MS,
    min_gap_ms: int = DEFAULT_MIN_GAP_MS,
) -> pd.DataFrame:
    """Compute screen active bouts for a single time window."""
    if device_state_data.empty:
        return pd.DataFrame(columns=["start", "end", "duration_ms"])

    # Ensure we have required columns
    if "timestamp" not in device_state_data.columns or "value" not in device_state_data.columns:
        return pd.DataFrame(columns=["start", "end", "duration_ms"])

    # Sort by timestamp
    df = device_state_data.sort_values("timestamp").reset_index(drop=True)

    if len(df) < 2:
        return pd.DataFrame(columns=["start", "end", "duration_ms"])

    # Define on/off event sets
    on_events = {SCREEN_ON, UNLOCKED}
    off_events = {SCREEN_OFF, LOCKED}

    bouts = []
    bout_start = None

    for i in range(len(df)):
        current_value = df.loc[i, "value"]
        current_time = df.loc[i, "timestamp"]

        # Skip rapid duplicate events
        if i > 0:
            prev_time = df.loc[i - 1, "timestamp"]
            prev_value = df.loc[i - 1, "value"]
            elapsed = current_time - prev_time

            # Skip if same type of event within min_gap
            if elapsed < min_gap_ms and current_value in on_events and prev_value in on_events:
                continue

        # Start a new bout
        if bout_start is None and current_value in on_events:
            bout_start = current_time

        # End current bout
        elif bout_start is not None and current_value in off_events:
            duration = current_time - bout_start

            # Only include bouts within threshold
            if duration <= duration_threshold:
                bouts.append(
                    {
                        "start": int(bout_start),
                        "end": int(current_time),
                        "duration_ms": int(duration),
                    }
                )

            bout_start = None

    # Handle unclosed bout at end (if last event is off)
    if bout_start is not None and len(df) > 0:
        last_value = df.iloc[-1]["value"]
        last_time = df.iloc[-1]["timestamp"]
        if last_value in off_events:
            duration = last_time - bout_start
            if duration <= duration_threshold:
                bouts.append(
                    {
                        "start": int(bout_start),
                        "end": int(last_time),
                        "duration_ms": int(duration),
                    }
                )

    if not bouts:
        return pd.DataFrame(columns=["start", "end", "duration_ms"])

    return pd.DataFrame(bouts)


def screen_active(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    duration_threshold: int = DEFAULT_DURATION_THRESHOLD_MS,
    min_gap_ms: int = DEFAULT_MIN_GAP_MS,
) -> Union[pd.DataFrame, Dict]:
    """
    Detect screen active bouts from device_state data.

    A screen active bout starts with a screen_on (0) or unlocked (3) event
    and ends with a screen_off (1) or locked (2) event.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches device state data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded device state data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
        If provided, returns count of screen active bouts per window.
    duration_threshold : int, optional
        Maximum bout duration in ms. Bouts longer than this are excluded.
        Default is 2 hours.
    min_gap_ms : int, optional
        Minimum time gap between events. Events closer than this with
        same state are treated as duplicates. Default is 1 second.

    Returns
    -------
    pd.DataFrame or dict
        If resolution is None: DataFrame with columns start, end, duration_ms.

        If resolution is provided: Dict with 'data' list of
        {'timestamp': ..., 'value': bout_count} for each window.
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        device_data = fetch_device_state(id, start, end)
    elif data is not None:
        device_data = data
        if not device_data.empty and "timestamp" in device_data.columns:
            if start is None:
                start = int(device_data["timestamp"].min())
            if end is None:
                end = int(device_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    # No resolution: return raw bout data
    if resolution is None:
        bouts_df = _compute_screen_active_single(device_data, duration_threshold, min_gap_ms)
        if id is not None:
            return {
                "timestamp": start,
                "duration": end - start,
                "data": bouts_df.to_dict("records") if not bouts_df.empty else [],
            }
        return bouts_df

    # Resolution mode: return bout count per window
    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if device_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (device_data["timestamp"] >= window_start) & (
                device_data["timestamp"] < window_end
            )
            window_data = device_data[mask]

        bouts_df = _compute_screen_active_single(window_data, duration_threshold, min_gap_ms)
        value = len(bouts_df) if not bouts_df.empty else 0

        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
