# Features Overview

LAMP-Toolkit provides a comprehensive set of features for analyzing digital phenotyping data. Features are organized by domain and follow a consistent API pattern.

## Quick Reference

```python
from lamp_toolkit import run, list_features

# See all available features
print(list_features())

# Extract multiple features at once
df = run('U123', features=['hometime', 'step_count', 'call_number'], start=start, end=end)
```

## Feature Categories

### Location Features

GPS-based mobility and location features.

| Feature | Description | Unit | Source |
|---------|-------------|------|--------|
| `hometime` | Time spent at most-visited location | ms | Native GPS |
| `entropy` | Shannon entropy of location distribution | bits | Native GPS |
| `trips` | Detected trips with start/end times | count | Native GPS |
| `significant_locations` | Clustered significant places | count | Native GPS |
| `trip_distance` | Total distance traveled | km | Native GPS |
| `trip_duration` | Time spent traveling | ms | Native GPS |

[Location Features →](location.md)

### Screen Features

Screen state and device usage features.

| Feature | Description | Unit | Source |
|---------|-------------|------|--------|
| `screen_duration` | Total screen-on time | ms | Native |
| `screen_unlocks` | Number of device unlocks | count | Native |
| `screen_active` | Number of active screen sessions | count | Native |
| `screen_wakes` | Number of screen activations | count | SensorKit |
| `screen_unlock_duration` | Total unlock duration | ms | SensorKit |
| `inactive_duration` | Time with no activity | ms | Native |

[Screen Features →](screen.md)

### Communication Features

Call and text messaging features. Data comes from both native logs and SensorKit.

| Feature | Description | Unit | Source |
|---------|-------------|------|--------|
| `call_number` | Total calls | count | Native + SensorKit |
| `call_number_incoming` | Incoming calls | count | Native + SensorKit |
| `call_number_outgoing` | Outgoing calls | count | Native + SensorKit |
| `call_duration` | Total call duration | ms | Native + SensorKit |
| `call_degree` | Unique call contacts | count | Native + SensorKit |
| `text_number` | Total text messages | count | Native + SensorKit |
| `text_number_incoming` | Incoming texts | count | Native + SensorKit |
| `text_number_outgoing` | Outgoing texts | count | Native + SensorKit |
| `text_degree` | Unique text contacts | count | Native + SensorKit |

[Communication Features →](communication.md)

### Health Features

HealthKit, Health Connect, and wearable device features.

| Feature | Description | Unit | Source |
|---------|-------------|------|--------|
| `step_count` | Daily step count | count | HealthKit/Pedometer |
| `sleep_duration` | Sleep duration | ms | HealthKit |
| `battery_level` | Device battery level | % | Native |
| `mean_hr` | Mean heart rate | BPM | HealthKit |
| `min_hr` | Minimum heart rate | BPM | HealthKit |
| `max_hr` | Maximum heart rate | BPM | HealthKit |
| `median_hr` | Median heart rate | BPM | HealthKit |
| `resting_hr` | Resting heart rate (5th percentile) | BPM | HealthKit |
| `std_hr` | Heart rate standard deviation | BPM | HealthKit |
| `hrv_rmssd` | HRV via RMSSD method | ms | HealthKit |

[Health Features →](health.md)

### Motion Features

Accelerometer and motion-based features.

| Feature | Description | Unit | Source |
|---------|-------------|------|--------|
| `acc_jerk` | Rate of acceleration change | m/s³ | Native |

Note: Motion features are "expensive" (require fetching large accelerometer datasets) and are excluded from the default feature list. Use `list_features(include_expensive=True)` to include them.

[Motion Features →](motion.md)

### Device Features

Device-level usage features.

| Feature | Description | Unit | Source |
|---------|-------------|------|--------|
| `nearby_device_count` | Nearby Bluetooth devices | count | Native |

[Device Features →](device.md)

## Data Source Tracking

The toolkit tracks where data comes from. Output columns include source suffixes:

| Suffix | Description |
|--------|-------------|
| `__native` | Native phone sensors (GPS, accelerometer, screen state, telephony) |
| `__sensorkit` | iOS SensorKit aggregated data |
| `__apple_health` | HealthKit data |
| `__apple_watch` | Apple Watch data |
| `__fitbit` | Fitbit synced data |
| `__garmin` | Garmin synced data |

Example output columns:
- `hometime__native` - Home time from native GPS
- `step_count__apple_health` - Steps from HealthKit
- `call_number__sensorkit` - Call count from SensorKit

## Common API Pattern

All features follow this pattern:

```python
def feature_name(
    id: Optional[str] = None,           # Participant ID for LAMP API
    data: Optional[pd.DataFrame] = None, # Pre-loaded data
    start: Optional[int] = None,         # Start timestamp (ms)
    end: Optional[int] = None,           # End timestamp (ms)
    resolution: Optional[int] = None,    # Window size for aggregation
    **kwargs,                            # Feature-specific parameters
) -> Union[value, Dict]:
    """
    Returns:
        - Single value if resolution is None
        - Dict with 'data' key if resolution is provided
    """
```

## Resolution Parameter

When `resolution` is provided, features return windowed results:

```python
from lamp_toolkit.features.health import heart_rate
from lamp_toolkit.core import MS_IN_DAY

result = heart_rate(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY,
    feature='mean'
)

# Returns:
# {
#     'timestamp': start,
#     'duration': end - start,
#     'resolution': 86400000,
#     'data': [
#         {'timestamp': day1_start, 'value': 72.5},
#         {'timestamp': day2_start, 'value': 74.1},
#         ...
#     ]
# }
```

## Sensor Origins

The toolkit fetches from these LAMP sensor origins:

| Data Type | Sensor Origins |
|-----------|---------------|
| GPS | `lamp.gps` |
| Steps | `lamp.steps` (HealthKit), `lamp.pedometer` (native) |
| Heart Rate | `lamp.heart_rate` |
| Sleep | `lamp.sleep` |
| Screen | `lamp.device_state`, `lamp.screen_state` |
| Calls | `lamp.telephony`, `lamp.calls`, `com.apple.sensorkit.phone_usage` |
| Messages | `lamp.sms`, `com.apple.sensorkit.messages_usage` |
| Device Usage | `com.apple.sensorkit.device_usage` |
| Visits | `com.apple.sensorkit.visits` |
| Accelerometer | `lamp.accelerometer` |
| Nearby Devices | `lamp.nearby_device` |

## Exporting Results

Use the `beautify()` function to export clean, organized output:

```python
from lamp_toolkit import run, beautify

df = run('U123', start=start, end=end)

# Export by category
files = beautify(df, './output', format='by_category')
# Creates: location.csv, screen.csv, health.csv, communication.csv

# Export by source
files = beautify(df, './output', format='by_source')
# Creates: native.csv, sensorkit.csv, apple_health.csv
```
