# LAMP-toolkit

[![Tests](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/actions/workflows/test.yml/badge.svg)](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/actions/workflows/test.yml)
![Coverage](https://img.shields.io/endpoint?url=https://gist.githubusercontent.com/MattMatt27/COVERAGE_GIST_ID/raw/lamp-toolkit-coverage.json)
![Version](https://img.shields.io/badge/version-0.0.1-blue)
![Python](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

Data analysis toolkit for the [LAMP Platform](https://docs.lamp.digital/).

## Project status

**Pre-release (v0.0.1), working toward the `0.1.0` milestone.** The test suite is
healthy — **188 passing, 1 `xfail`** — and the coverage badge shows where the
suite stands (currently ~29%, trending up toward the `0.1.0` target).

Coverage is a **visible metric, not a hard build gate**: the Coverage Badge
workflow measures it and publishes the number without failing the build, so the
Tests badge reflects whether tests pass. The `fail_under = 70` target stays
documented in `pyproject.toml` for local runs and gets ratcheted up as coverage
is added. Two known items still open:

- **Lint cleanups** (own [Lint workflow](../../actions/workflows/lint.yml)): a
  few pre-existing unused-variable warnings (`analytics/messaging.py`,
  `monitoring/engagement.py`, `workflows/data_quality_report.py`) remain to tidy.
- **One `xfail`.** `TestStepCount::test_typical_day_steps` is a known
  cumulative-vs-sum value bug (returns 22600 vs 8500) pending adjudication —
  see [`parity/DIVERGENCES.md`](parity/DIVERGENCES.md).

The [`parity/`](parity/) harness validates feature values against LAMP-cortex;
`DIVERGENCES.md` tracks every known correctness question.

## Installation

```bash
pip install lamp-toolkit

# With location features (requires scikit-learn, geopy)
pip install lamp-toolkit[location]

# All optional dependencies
pip install lamp-toolkit[all]
```

## Quick Start

```python
import LAMP
from lamp_toolkit import run, list_features, beautify

# Connect to LAMP
LAMP.connect()

# See available features
print(list_features())

# Extract features for a participant
df = run(
    'U1234567890',
    features=['hometime', 'step_count', 'call_number', 'mean_hr'],
    start=start_time,
    end=end_time
)

# Export clean, organized output
files = beautify(df, './output', format='by_category')
```

## Output Format

The toolkit tracks data sources automatically. Output columns include source suffixes:

| Column Pattern | Description |
|----------------|-------------|
| `feature__native` | Data from native phone sensors (GPS, accelerometer, etc.) |
| `feature__sensorkit` | Aggregated data from iOS SensorKit |
| `feature__apple_health` | HealthKit data (steps, heart rate, sleep) |
| `feature__fitbit` | Data synced from Fitbit |
| `feature__apple_watch` | Data from Apple Watch |

Example output:
```
id, timestamp, datetime, step_count__apple_health, call_number__native, call_number__sensorkit, mean_hr__apple_watch
U123, 1735689600000, 2025-01-01, 8500, 0, 12, 72.5
```

## Export & Beautify

Transform raw output into clean, organized files:

```python
from lamp_toolkit import run, beautify, export_report

df = run('U123', start=start, end=end)

# Option 1: Separate files by category (location, screen, health, etc.)
files = beautify(df, './output', format='by_category')

# Option 2: Separate files by data source (native, sensorkit, apple_health)
files = beautify(df, './output', format='by_source')

# Option 3: Single cleaned file with human-readable names
files = beautify(df, './output', format='combined')

# Option 4: Daily summary with key metrics
files = beautify(df, './output', format='summary')

# Generate a markdown report with statistics
report_path = export_report(df, './output')
```

The beautify function:
- Converts durations from milliseconds to minutes/hours
- Renames columns to human-readable labels (e.g., "Home Time (hrs)" instead of "hometime__native")
- Organizes output into participant folders
- Groups related features together

## Features

### Location Features
| Feature | Description | Source |
|---------|-------------|--------|
| `hometime` | Time spent at most-visited location | Native GPS |
| `entropy` | Location entropy (mobility diversity) | Native GPS |
| `trips` | Movement trip detection | Native GPS |
| `significant_locations` | Location clustering | Native GPS |
| `trip_distance` | Total trip distance per window (km) | Native GPS |
| `trip_duration` | Total trip duration per window | Native GPS |

### Screen Features
| Feature | Description | Source |
|---------|-------------|--------|
| `screen_duration` | Total screen-on time | Native |
| `screen_unlocks` | Number of screen unlocks | Native |
| `screen_active` | Number of active screen sessions | Native |
| `screen_wakes` | Number of screen wakes | SensorKit |
| `screen_unlock_duration` | Total unlock duration | SensorKit |
| `inactive_duration` | Device inactive time | Native |

### Communication Features
| Feature | Description | Source |
|---------|-------------|--------|
| `call_number` | Total calls | Native + SensorKit |
| `call_number_incoming` | Incoming calls | Native + SensorKit |
| `call_number_outgoing` | Outgoing calls | Native + SensorKit |
| `call_duration` | Total call duration | Native + SensorKit |
| `call_degree` | Unique contacts called | Native + SensorKit |
| `text_number` | Total texts | Native + SensorKit |
| `text_number_incoming` | Incoming texts | Native + SensorKit |
| `text_number_outgoing` | Outgoing texts | Native + SensorKit |
| `text_degree` | Unique contacts texted | Native + SensorKit |

### Health Features
| Feature | Description | Source |
|---------|-------------|--------|
| `step_count` | Daily step count | HealthKit/Pedometer |
| `sleep_duration` | Sleep duration | HealthKit |
| `battery_level` | Device battery level (%) | Native |
| `mean_hr` | Average heart rate (bpm) | HealthKit |
| `min_hr` | Minimum heart rate (bpm) | HealthKit |
| `max_hr` | Maximum heart rate (bpm) | HealthKit |
| `median_hr` | Median heart rate (bpm) | HealthKit |
| `resting_hr` | Resting heart rate (bpm) | HealthKit |
| `std_hr` | Heart rate standard deviation | HealthKit |
| `hrv_rmssd` | Heart rate variability (RMSSD) | HealthKit |

### Motion Features
| Feature | Description | Source |
|---------|-------------|--------|
| `acc_jerk` | Accelerometer jerk (movement intensity) | Native |

### Device Features
| Feature | Description | Source |
|---------|-------------|--------|
| `nearby_device_count` | Nearby Bluetooth devices | Native |

## Data Sources

The toolkit fetches data from multiple sensor origins:

| Sensor | iOS Origin | Description |
|--------|------------|-------------|
| GPS | `lamp.gps` | Location coordinates |
| Steps | `lamp.steps`, `lamp.pedometer` | Step counts from HealthKit + CMPedometer |
| Calls | `lamp.telephony`, `lamp.calls`, `com.apple.sensorkit.phone_usage` | Call logs + SensorKit aggregates |
| Messages | `lamp.sms`, `com.apple.sensorkit.messages_usage` | SMS logs + SensorKit aggregates |
| Screen | `lamp.device_state`, `lamp.screen_state` | Screen on/off/lock events |
| Device Usage | `com.apple.sensorkit.device_usage` | SensorKit screen/unlock aggregates |
| Heart Rate | `lamp.heart_rate` | HealthKit heart rate samples |
| Sleep | `lamp.sleep` | HealthKit sleep analysis |

## Migration from cortex

```python
# Before (cortex)
import cortex
results = cortex.run(id='U123', features=['hometime'], start=s, end=e)

# After (lamp-toolkit) - nearly identical!
from lamp_toolkit import run
results = run('U123', features=['hometime'], start=s, end=e)
```

Key differences:
- `features` parameter is optional (defaults to all non-expensive features)
- Output includes source suffixes for multi-source features
- Built-in retry logic for API resilience
- New `beautify()` function for clean exports

## API Reference

### `run(id_or_set, features=None, ...)`

Extract features for one or more participants.

```python
df = run(
    id_or_set='U123',           # Participant, study, or researcher ID
    features=['hometime'],       # Optional, defaults to all features
    start=start_ms,              # Start time (epoch ms)
    end=end_ms,                  # End time (epoch ms)
    resolution=86400000,         # Window size (default: 1 day)
    print_logs=False,            # Verbose logging
)
```

### `list_features(include_expensive=False)`

List available feature names.

```python
features = list_features()  # Excludes expensive features like acc_jerk
all_features = list_features(include_expensive=True)
```

### `beautify(df, output_dir, format='by_category', ...)`

Export clean, organized output files.

```python
files = beautify(
    df,                          # DataFrame from run()
    output_dir='./output',       # Output directory
    format='by_category',        # by_category, by_source, combined, summary
    convert_units=True,          # Convert ms to minutes/hours
    clean_names=True,            # Human-readable column names
)
```

### `export_report(df, output_dir, include_stats=True)`

Generate a markdown report with statistics.

```python
report_path = export_report(df, './output')
```

## Documentation

See the [full documentation](https://docs.lamp.digital/) for detailed API reference.

## License

MIT License - see LICENSE file for details.
