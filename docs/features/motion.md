# Motion Features

Accelerometer and motion-based features from native phone sensors.

## Data Sources

| Sensor Origin | Source | Description |
|---------------|--------|-------------|
| `lamp.accelerometer` | native | Raw accelerometer readings (x, y, z) |

**Output columns:** Motion features use the `__native` suffix (e.g., `acc_jerk__native`).

> **Note:** Motion features are "expensive" because they require fetching large accelerometer datasets. They are excluded from the default feature list. Use `list_features(include_expensive=True)` to include them, or request them explicitly.

## Features

### acc_jerk

Rate of change of acceleration (jerk). This is the derivative of acceleration and indicates sudden movements or impacts.

| Property | Value |
|----------|-------|
| **Unit** | m/s³ |
| **Source** | native |
| **Output** | `acc_jerk__native` |
| **Export** | "Accelerometer Jerk (Phone)" |
| **Expensive** | Yes |

```python
from lamp_toolkit.features.motion import acc_jerk
from lamp_toolkit.core import MS_IN_DAY

# Mean jerk over period
jerk = acc_jerk(id='U123', start=start, end=end)

# Daily jerk values
daily = acc_jerk(id='U123', start=start, end=end, resolution=MS_IN_DAY)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `threshold` | int | 500 | Maximum time gap (ms) between consecutive readings. Points with larger gaps are excluded as jerk becomes meaningless. |

```python
# With custom threshold
jerk = acc_jerk(id='U123', start=start, end=end, threshold=1000)
```

## Data Format

Accelerometer data should have x, y, z columns:

```python
pd.DataFrame([
    {'timestamp': 1700000000000, 'x': 0.01, 'y': 0.02, 'z': 9.8},
    {'timestamp': 1700000000100, 'x': 0.02, 'y': 0.03, 'z': 9.81},
])
```

## Computation

Jerk is computed as:

1. Calculate acceleration magnitude: `a = sqrt(x² + y² + z²)`
2. Compute time differences between consecutive readings
3. Calculate jerk: `jerk = Δa / Δt`
4. Filter out readings where `Δt > threshold`
5. Return mean jerk for the period

## Use Cases

- **Fall detection**: High jerk values may indicate falls or sudden impacts
- **Activity classification**: Different activities have characteristic jerk patterns
- **Gait analysis**: Walking patterns produce predictable jerk signatures
