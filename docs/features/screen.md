# Screen Features

Screen state and device usage features from multiple sources.

## Data Sources

| Sensor Origin | Source | Description |
|---------------|--------|-------------|
| `lamp.device_state` | native | Device state events (screen on/off, lock) |
| `lamp.screen_state` | native | Screen state changes |
| `com.apple.sensorkit.device_usage` | sensorkit | iOS SensorKit aggregated screen data |

**Output columns:** Native features use `__native` suffix, SensorKit features use `__sensorkit` suffix.

## Features

### screen_duration

Total time the screen was active.

| Property | Value |
|----------|-------|
| **Unit** | milliseconds |
| **Source** | native |
| **Output** | `screen_duration__native` |
| **Export** | "Screen Time (Phone)" |

```python
from lamp_toolkit.features.screen import screen_duration
from lamp_toolkit.core import MS_IN_DAY

# Total screen time
total = screen_duration(id='U123', start=start, end=end)

# Daily screen time
daily = screen_duration(id='U123', start=start, end=end, resolution=MS_IN_DAY)
```

### screen_unlocks

Number of device unlock events.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Source** | native |
| **Output** | `screen_unlocks__native` |
| **Export** | "Screen Unlocks (Phone)" |

```python
from lamp_toolkit.features.screen import screen_unlocks

unlocks = screen_unlocks(id='U123', start=start, end=end)
```

### screen_active

Number of active screen sessions.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Source** | native |
| **Output** | `screen_active__native` |
| **Export** | "Active Screen Sessions (Phone)" |

```python
from lamp_toolkit.features.screen import screen_active

sessions = screen_active(id='U123', start=start, end=end)
```

### screen_wakes

Number of screen activation events (from SensorKit).

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Source** | sensorkit |
| **Output** | `screen_wakes__sensorkit` |
| **Export** | "Screen Wakes (SensorKit)" |

```python
from lamp_toolkit.features.screen import screen_wakes

wakes = screen_wakes(id='U123', start=start, end=end)
```

### screen_unlock_duration

Total unlock duration (from SensorKit).

| Property | Value |
|----------|-------|
| **Unit** | milliseconds |
| **Source** | sensorkit |
| **Output** | `screen_unlock_duration__sensorkit` |
| **Export** | "Unlock Duration (SensorKit)" |

```python
from lamp_toolkit.features.screen import screen_unlock_duration

duration = screen_unlock_duration(id='U123', start=start, end=end)
```

### inactive_duration

Time with no device activity.

| Property | Value |
|----------|-------|
| **Unit** | milliseconds |
| **Source** | native |
| **Output** | `inactive_duration__native` |
| **Export** | "Inactive Duration (Phone)" |

```python
from lamp_toolkit.features.screen import inactive_duration

inactive = inactive_duration(id='U123', start=start, end=end)
```

## Native vs SensorKit

- **Native** features (`screen_duration`, `screen_unlocks`, `screen_active`) are computed from raw device state events, providing precise timing.
- **SensorKit** features (`screen_wakes`, `screen_unlock_duration`) come from iOS pre-aggregated data, available even when the app isn't running.

Use both sources together for the most complete picture of device usage.
