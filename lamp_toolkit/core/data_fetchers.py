"""
Data fetching utilities for LAMP API.

Provides simple functions to fetch sensor data by participant ID.
Used internally by feature functions.
"""

import logging
import time
from functools import wraps
from typing import Optional, Callable, TypeVar, Any

import pandas as pd

try:
    import LAMP
    LAMP_AVAILABLE = True
except ImportError:
    LAMP_AVAILABLE = False

log = logging.getLogger(__name__)

T = TypeVar('T')


def _retry_with_backoff(
    func: Callable[..., T],
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    backoff_factor: float = 2.0,
) -> T:
    """
    Execute a function with exponential backoff retry on failure.

    Retries on common transient errors (502, 503, 504, connection errors).

    Parameters
    ----------
    func : callable
        Function to execute
    max_retries : int
        Maximum number of retry attempts
    base_delay : float
        Initial delay between retries (seconds)
    max_delay : float
        Maximum delay between retries (seconds)
    backoff_factor : float
        Multiplier for delay on each retry

    Returns
    -------
    T
        Result of the function call

    Raises
    ------
    Exception
        The last exception if all retries fail
    """
    last_exception = None
    delay = base_delay

    for attempt in range(max_retries + 1):
        try:
            return func()
        except Exception as e:
            last_exception = e
            error_str = str(e)

            # Check if this is a retryable error
            retryable = any(code in error_str for code in ['502', '503', '504', 'Connection', 'Timeout', 'timed out'])

            if not retryable or attempt >= max_retries:
                raise

            log.warning(f"Request failed (attempt {attempt + 1}/{max_retries + 1}): {e}. Retrying in {delay:.1f}s...")
            time.sleep(delay)
            delay = min(delay * backoff_factor, max_delay)

    raise last_exception


def _check_lamp_available():
    """Raise ImportError if LAMP is not available."""
    if not LAMP_AVAILABLE:
        raise ImportError(
            "LAMP-core package is required when passing participant ID. "
            "Install with: pip install LAMP-core"
        )


def fetch_gps(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch GPS data from LAMP API.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        GPS data with timestamp, latitude, longitude, etc.
    """
    _check_lamp_available()

    events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.gps',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if not events:
        return pd.DataFrame()

    rows = []
    for event in events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            row.update(event['data'])
        rows.append(row)

    return pd.DataFrame(rows)


def fetch_device_state(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch device state (screen) data from LAMP API.

    Fetches individual screen state events from LAMP. These are raw events
    with state values (0=off, 1=on, 2=locked, 3=unlocked).

    Note: For SensorKit aggregated screen data (totalScreenWakes,
    totalUnlockDuration), use fetch_device_usage() instead.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Device state data with timestamp and value columns.
    """
    _check_lamp_available()

    # Fetch from both device_state and screen_state origins
    # (they're the same data type, just different naming conventions)
    device_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.device_state',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    screen_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.screen_state',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    all_events = (device_events or []) + (screen_events or [])

    if not all_events:
        return pd.DataFrame(columns=['timestamp', 'value'])

    rows = []
    for event in all_events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            row.update(event['data'])
        elif 'data' in event:
            row['value'] = event['data']
        rows.append(row)

    df = pd.DataFrame(rows)
    df = df.sort_values('timestamp').drop_duplicates(subset=['timestamp']).reset_index(drop=True)

    return df


def fetch_telephony(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch telephony (call) data from LAMP API.

    Fetches from multiple sources:
    - lamp.telephony: Direct call logs (individual events)
    - lamp.calls: Alternative call sensor (used by cortex)
    - com.apple.sensorkit.phone_usage: SensorKit phone usage report (iOS)

    The 'source' column indicates the origin.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Telephony data with timestamp, type, duration, trace, source.
        The 'source' column indicates the data origin.
    """
    _check_lamp_available()

    all_rows = []

    # Fetch direct telephony logs (lamp.telephony)
    telephony_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.telephony',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if telephony_events:
        log.debug(f"Found {len(telephony_events)} lamp.telephony events")
        for event in telephony_events:
            row = {'timestamp': event.get('timestamp'), 'source': 'native'}
            if 'data' in event and isinstance(event['data'], dict):
                row.update(event['data'])
            all_rows.append(row)

    # Fetch lamp.calls (alternative sensor used by cortex)
    calls_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.calls',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if calls_events:
        log.debug(f"Found {len(calls_events)} lamp.calls events")
        for event in calls_events:
            row = {'timestamp': event.get('timestamp'), 'source': 'native'}
            if 'data' in event and isinstance(event['data'], dict):
                row.update(event['data'])
            all_rows.append(row)

    # Fetch SensorKit phone_usage report (com.apple.sensorkit.phone_usage)
    # This is the actual sensor identifier used by iOS SensorKit
    phone_usage_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='com.apple.sensorkit.phone_usage',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if phone_usage_events:
        log.debug(f"Found {len(phone_usage_events)} SensorKit phone_usage events")
        for event in phone_usage_events:
            data = event.get('data', {})
            if not isinstance(data, dict):
                continue
            row = {
                'timestamp': event.get('timestamp'),
                'source': 'sensorkit',
                # Map SensorKit fields to standard fields
                'incoming_count': data.get('totalIncomingCalls'),
                'outgoing_count': data.get('totalOutgoingCalls'),
                'duration': data.get('totalCallDuration') or data.get('totalPhoneDuration'),
                'unique_contacts': data.get('totalUniqueContacts'),
            }
            all_rows.append(row)

    if not all_rows:
        log.debug("No telephony data found from any source")
        return pd.DataFrame()

    log.debug(f"Total telephony rows: {len(all_rows)}")
    return pd.DataFrame(all_rows)


def fetch_steps(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch steps data from LAMP API.

    Steps data can come from multiple sources:
    - lamp.steps: HealthKit/Health Connect data (Apple Watch, Fitbit, etc.)
    - lamp.pedometer: Native CMPedometer data (iOS) or native step counter (Android)

    The 'source' column indicates the data origin.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Steps data with timestamp, value, and source columns.
    """
    _check_lamp_available()

    all_rows = []

    # Fetch HealthKit/Health Connect steps (lamp.steps)
    steps_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.steps',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if steps_events:
        for event in steps_events:
            row = {'timestamp': event.get('timestamp')}
            if 'data' in event and isinstance(event['data'], dict):
                data = event['data']
                row['value'] = data.get('value')
                row['source'] = data.get('source')  # Bundle ID from HealthKit/Health Connect
                row['type'] = data.get('type')  # e.g., "step_count", "distance"
                row['device_model'] = data.get('device_model')  # e.g., "Watch", "iPhone"
            elif 'data' in event:
                row['value'] = event['data']
                row['source'] = None
                row['type'] = 'step_count'  # Assume legacy data is step_count
                row['device_model'] = None
            all_rows.append(row)

    # Fetch native pedometer steps (lamp.pedometer)
    # CMPedometer on iOS, native step counter on Android
    pedometer_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.pedometer',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if pedometer_events:
        for event in pedometer_events:
            row = {'timestamp': event.get('timestamp'), 'source': 'native'}
            if 'data' in event and isinstance(event['data'], dict):
                data = event['data']
                # CMPedometer uses numberOfSteps field
                row['value'] = data.get('numberOfSteps') or data.get('value')
                # Also capture other pedometer fields if present
                row['distance'] = data.get('distance')
                row['floors_ascended'] = data.get('floorsAscended')
                row['floors_descended'] = data.get('floorsDescended')
            elif 'data' in event:
                row['value'] = event['data']
            all_rows.append(row)

    if not all_rows:
        return pd.DataFrame(columns=['timestamp', 'value', 'source'])

    return pd.DataFrame(all_rows)


def fetch_accelerometer(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch accelerometer data from LAMP API.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Accelerometer data with timestamp, x, y, z.
    """
    _check_lamp_available()

    events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.accelerometer',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if not events:
        return pd.DataFrame()

    rows = []
    for event in events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            # Handle nested 'motion' field on some Android devices
            data = event['data']
            if 'motion' in data:
                row.update(data['motion'])
            else:
                row.update(data)
        rows.append(row)

    return pd.DataFrame(rows)


def fetch_sleep(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch sleep data from LAMP API.

    Sleep data can come from multiple sources (Apple Watch, iPhone,
    Fitbit, Oura, etc.). The 'source' column indicates the data origin.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Sleep data with timestamp, representation, duration, source.
    """
    _check_lamp_available()

    events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.sleep',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if not events:
        return pd.DataFrame(columns=['timestamp', 'value', 'source'])

    rows = []
    for event in events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            data = event['data']
            row['representation'] = data.get('representation')
            row['duration'] = data.get('duration')
            row['value'] = data.get('value', data.get('duration'))
            row['source'] = data.get('source')
        rows.append(row)

    return pd.DataFrame(rows)


def fetch_nearby_devices(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch nearby device data from LAMP API.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Nearby device data with timestamp, type, address.
    """
    _check_lamp_available()

    events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.nearby_device',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if not events:
        return pd.DataFrame()

    rows = []
    for event in events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            row.update(event['data'])
        rows.append(row)

    return pd.DataFrame(rows)


def fetch_visits(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch location visits data from LAMP API (SensorKit).

    This fetches the SensorKit visits report which contains significant
    location visits detected by iOS.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Visits data with timestamp, locationCategoryRepresentation,
        arrivalDateInterval, departureDateInterval.
    """
    _check_lamp_available()

    # Fetch SensorKit visits report (com.apple.sensorkit.visits)
    # This is the actual sensor identifier used by iOS SensorKit
    events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='com.apple.sensorkit.visits',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if not events:
        log.debug("No visits data found")
        return pd.DataFrame()

    log.debug(f"Found {len(events)} SensorKit visits events")
    rows = []
    for event in events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            row.update(event['data'])
        rows.append(row)

    return pd.DataFrame(rows)


def fetch_device_usage(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch device usage data from LAMP API (SensorKit).

    This fetches the SensorKit device usage report which contains:
    - totalScreenWakes: Number of times screen was woken
    - totalUnlockDuration: Total time device was unlocked (seconds)

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Device usage data with timestamp, totalScreenWakes, totalUnlockDuration, etc.
    """
    _check_lamp_available()

    # Fetch SensorKit device_usage report (com.apple.sensorkit.device_usage)
    # This is the actual sensor identifier used by iOS SensorKit
    events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='com.apple.sensorkit.device_usage',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if not events:
        log.debug("No device_usage data found")
        return pd.DataFrame()

    log.debug(f"Found {len(events)} SensorKit device_usage events")
    rows = []
    for event in events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            row.update(event['data'])
        rows.append(row)

    return pd.DataFrame(rows)


def fetch_messages(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """
    Fetch messages/SMS data from LAMP API.

    Fetches from multiple sources:
    - lamp.sms: Direct SMS logs (individual events)
    - com.apple.sensorkit.messages_usage: SensorKit messages report (iOS)

    The 'source' column indicates the origin.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)

    Returns
    -------
    pd.DataFrame
        Messages data with timestamp, source, and message counts.
        The 'source' column indicates the data origin.
    """
    _check_lamp_available()

    all_rows = []

    # Fetch direct SMS logs (lamp.sms)
    sms_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='lamp.sms',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if sms_events:
        log.debug(f"Found {len(sms_events)} direct SMS events")
        for event in sms_events:
            row = {'timestamp': event.get('timestamp'), 'source': 'sms'}
            if 'data' in event and isinstance(event['data'], dict):
                row.update(event['data'])
            all_rows.append(row)

    # Fetch SensorKit messages_usage report (com.apple.sensorkit.messages_usage)
    # This is the actual sensor identifier used by iOS SensorKit
    messages_usage_events = _retry_with_backoff(
        lambda: LAMP.SensorEvent.all_by_participant(
            participant_id,
            origin='com.apple.sensorkit.messages_usage',
            _from=start,
            to=end,
            _limit=0
        )['data']
    )

    if messages_usage_events:
        log.debug(f"Found {len(messages_usage_events)} SensorKit messages_usage events")
        for event in messages_usage_events:
            data = event.get('data', {})
            if not isinstance(data, dict):
                continue
            row = {
                'timestamp': event.get('timestamp'),
                'source': 'sensorkit',
                # Map SensorKit fields to standard fields
                'incoming_count': data.get('totalIncomingMessages'),
                'outgoing_count': data.get('totalOutgoingMessages'),
                'unique_contacts': data.get('totalUniqueContacts'),
            }
            all_rows.append(row)

    if not all_rows:
        log.debug("No message data found from any source")
        return pd.DataFrame()

    log.debug(f"Total message rows: {len(all_rows)}")
    return pd.DataFrame(all_rows)


def fetch_heart_rate(
    participant_id: str,
    start: int,
    end: int,
    _limit: int = 10000,
) -> pd.DataFrame:
    """
    Fetch heart rate data from LAMP API.

    Heart rate data can be large, so this function paginates through all
    available data in the time window.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int
        Start time (epoch ms)
    end : int
        End time (epoch ms)
    _limit : int, default=10000
        Maximum events per API request (for pagination)

    Returns
    -------
    pd.DataFrame
        Heart rate data with columns: timestamp, value, source, device
    """
    _check_lamp_available()

    all_events = []
    last_timestamp = end

    # Paginate through all data
    while True:
        # Capture last_timestamp in closure using default arg
        current_ts = last_timestamp
        events = _retry_with_backoff(
            lambda ts=current_ts: LAMP.SensorEvent.all_by_participant(
                participant_id,
                origin='lamp.heart_rate',
                _from=int(start),
                to=int(ts),
                _limit=_limit
            )['data']
        )

        if not events:
            break

        all_events.extend(events)

        if len(events) < _limit:
            break

        last_timestamp = events[-1]['timestamp']

    if not all_events:
        return pd.DataFrame(columns=['timestamp', 'value', 'source', 'device'])

    rows = []
    for event in all_events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            row['value'] = event['data'].get('value')
            row['source'] = event['data'].get('source')
            device_info = event['data'].get('device', {})
            if isinstance(device_info, dict):
                row['device'] = device_info.get('model')
            else:
                row['device'] = None
        rows.append(row)

    return pd.DataFrame(rows)


def fetch_activity_events(participant_id: str, start: Optional[int] = None, end: Optional[int] = None) -> pd.DataFrame:
    """
    Fetch activity events from LAMP API.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID
    start : int, optional
        Start time (epoch ms). If None, no lower bound.
    end : int, optional
        End time (epoch ms). If None, no upper bound.

    Returns
    -------
    pd.DataFrame
        Activity events with timestamp, activity, etc.
    """
    _check_lamp_available()

    kwargs = {}
    if start is not None:
        kwargs['_from'] = start
    if end is not None:
        kwargs['to'] = end

    events = _retry_with_backoff(
        lambda: LAMP.ActivityEvent.all_by_participant(participant_id, **kwargs)['data']
    )

    if not events:
        return pd.DataFrame()

    return pd.DataFrame(events)
