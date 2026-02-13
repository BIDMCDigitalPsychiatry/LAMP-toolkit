# Device Features

Device-level usage and environment features from native sensors.

## Data Sources

| Sensor Origin | Source | Description |
|---------------|--------|-------------|
| `lamp.nearby_device` | native | Bluetooth device scans |
| `com.apple.sensorkit.device_usage` | sensorkit | iOS SensorKit device usage |

**Output columns:** Device features use the `__native` suffix (e.g., `nearby_device_count__native`).

## Features

### nearby_device_count

Number of nearby Bluetooth devices detected. This can serve as a proxy for social context or crowded environments.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Source** | native |
| **Output** | `nearby_device_count__native` |
| **Export** | "Nearby Devices (Phone)" |

```python
from lamp_toolkit.features.device import nearby_device_count
from lamp_toolkit.core import MS_IN_DAY

# Mean device count
count = nearby_device_count(id='U123', start=start, end=end)

# Daily device counts
daily = nearby_device_count(id='U123', start=start, end=end, resolution=MS_IN_DAY)
```

## Use Cases

- **Social context**: More nearby devices may indicate public spaces, gatherings, or work environments
- **Isolation detection**: Consistently low device counts may indicate isolation
- **Location inference**: Combined with other features, can help characterize locations

## Data Format

Nearby device data contains device scan results:

```python
pd.DataFrame([
    {'timestamp': 1700000000000, 'count': 5},
    {'timestamp': 1700003600000, 'count': 12},
])
```

## Privacy Note

The nearby device feature only captures the count of detected devices, not their identifiers or any other information. This preserves privacy while still providing useful environmental context.
