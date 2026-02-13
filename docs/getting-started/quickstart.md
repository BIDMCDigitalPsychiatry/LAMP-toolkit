# Quick Start

This guide will get you up and running with LAMP-Toolkit in minutes.

## Connect to LAMP

```python
import LAMP

# Connect using environment variables (LAMP_ACCESS_KEY, LAMP_SECRET_KEY, LAMP_SERVER)
LAMP.connect()

# Or connect with explicit credentials
LAMP.connect(access_key='...', secret_key='...', server_address='api.lamp.digital')
```

## Basic Usage: run()

The `run()` function is the main entry point for feature extraction.

```python
from lamp_toolkit import run, list_features

# See available features
print(list_features())
# ['battery_level', 'call_degree', 'call_duration', 'call_number', ...]

# Extract features for a participant
df = run(
    'U1234567890',
    features=['hometime', 'step_count', 'call_number', 'mean_hr'],
    start=1735689600000,  # Start timestamp (ms)
    end=1736294400000,    # End timestamp (ms)
)

print(df)
#         id           timestamp  ... step_count__apple_health  mean_hr__apple_watch
# 0  U1234567890  1735689600000  ...                     8500                  72.5
# 1  U1234567890  1735776000000  ...                     6200                  74.1
```

### All Features (Default)

```python
# If features is not specified, extracts all non-expensive features
df = run('U1234567890', start=start, end=end)
```

### Study-Wide Extraction

```python
# Extract for all participants in a study
df = run('study_abc123', features=['hometime', 'step_count'], start=start, end=end)

# Or all participants under a researcher
df = run('researcher_xyz', features=['hometime'], start=start, end=end)
```

## Understanding Output Columns

Output columns include source suffixes to track where data came from:

| Suffix | Description |
|--------|-------------|
| `__native` | Native phone sensors (GPS, accelerometer, screen state) |
| `__sensorkit` | iOS SensorKit aggregated data |
| `__apple_health` | HealthKit data |
| `__apple_watch` | Apple Watch data |
| `__fitbit` | Fitbit synced data |

Example columns: `step_count__apple_health`, `call_number__sensorkit`, `hometime__native`

## Exporting Clean Output

Use `beautify()` to transform raw output into organized, human-readable files.

```python
from lamp_toolkit import run, beautify, export_report

df = run('U1234567890', start=start, end=end)

# Export by category (creates location.csv, screen.csv, health.csv, etc.)
files = beautify(df, './output', format='by_category')

# Or by data source (creates native.csv, sensorkit.csv, apple_health.csv)
files = beautify(df, './output', format='by_source')

# Or a single cleaned file
files = beautify(df, './output', format='combined')

# Generate a statistics report
report = export_report(df, './output')
```

The beautify function:
- Converts durations from milliseconds to minutes/hours
- Renames columns to human-readable labels
- Organizes output into participant folders

## Individual Feature Usage

You can also use features individually:

```python
from lamp_toolkit.features.health import heart_rate, step_count
from lamp_toolkit.features.location import hometime, trips
from lamp_toolkit.core import MS_IN_DAY

# With participant ID
mean_hr = heart_rate(
    id='U1234567890',
    start=start,
    end=end,
    resolution=MS_IN_DAY,
    feature='mean'
)

# With pre-loaded DataFrame
import pandas as pd
hr_data = pd.read_csv('heart_rate_data.csv')
mean_hr = heart_rate(data=hr_data, feature='mean')
```

## Feature Output Formats

### Single Aggregate (no resolution)

```python
result = step_count(id='U123', start=start, end=end)
# Returns: 45000 (total steps)
```

### Windowed Results (with resolution)

```python
from lamp_toolkit.core import MS_IN_DAY

result = step_count(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY
)
# Returns:
# {
#     'timestamp': start,
#     'duration': end - start,
#     'resolution': 86400000,
#     'data': [
#         {'timestamp': day1, 'value': 8500},
#         {'timestamp': day2, 'value': 6200},
#         ...
#     ]
# }
```

## Available Features

### Location
- `hometime` - Time at home location
- `entropy` - Location diversity
- `trips` - Trip count
- `significant_locations` - Location clusters
- `trip_distance` - Distance traveled (km)
- `trip_duration` - Time traveling

### Screen
- `screen_duration` - Screen-on time
- `screen_unlocks` - Unlock count
- `screen_wakes` - Wake count (SensorKit)
- `screen_active` - Active sessions
- `screen_unlock_duration` - Unlock duration (SensorKit)

### Communication
- `call_number` / `call_number_incoming` / `call_number_outgoing`
- `call_duration` - Total call time
- `call_degree` - Unique contacts
- `text_number` / `text_number_incoming` / `text_number_outgoing`
- `text_degree` - Unique text contacts

### Health
- `step_count` - Daily steps
- `sleep_duration` - Sleep time
- `battery_level` - Battery %
- `mean_hr` / `min_hr` / `max_hr` / `median_hr` - Heart rate stats
- `resting_hr` - Resting heart rate
- `hrv_rmssd` - Heart rate variability

### Motion
- `acc_jerk` - Movement intensity (expensive, not in default list)

### Device
- `nearby_device_count` - Nearby Bluetooth devices

## Time Constants

```python
from lamp_toolkit.core import (
    MS_IN_SECOND,  # 1000
    MS_IN_MINUTE,  # 60000
    MS_IN_HOUR,    # 3600000
    MS_IN_DAY,     # 86400000
)
```

## Next Steps

- [Feature Reference](../features/index.md) - Detailed documentation for all features
- [API Reference](../api/features.md) - Complete API documentation
- [Migration Guide](./migration.md) - Migrating from cortex
