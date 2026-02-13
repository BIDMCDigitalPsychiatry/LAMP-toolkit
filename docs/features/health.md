# Health Features

Health features from HealthKit, Health Connect, wearable devices, and native sensors.

## Data Sources

| Sensor Origin | Source | Description |
|---------------|--------|-------------|
| `lamp.steps` | dynamic | HealthKit/Health Connect step counts |
| `lamp.pedometer` | native | Native CMPedometer step counts |
| `lamp.heart_rate` | dynamic | HealthKit heart rate samples |
| `lamp.sleep` | dynamic | HealthKit sleep analysis |
| `lamp.device_state` | native | Device battery level |

**Dynamic sources:** Step count, heart rate, and sleep features track their source (e.g., `apple_health`, `apple_watch`, `fitbit`) in the output column suffix.

## Heart Rate Features

Heart rate aggregates from HealthKit data.

### Available Features

| Feature | Description | Unit | Output Column |
|---------|-------------|------|---------------|
| `mean_hr` | Average heart rate | BPM | `mean_hr__<source>` |
| `min_hr` | Minimum heart rate | BPM | `min_hr__<source>` |
| `max_hr` | Maximum heart rate | BPM | `max_hr__<source>` |
| `median_hr` | Median heart rate | BPM | `median_hr__<source>` |
| `resting_hr` | 5th percentile (resting estimate) | BPM | `resting_hr__<source>` |
| `std_hr` | Standard deviation | BPM | `std_hr__<source>` |
| `hrv_rmssd` | HRV via RMSSD approximation | ms | `hrv_rmssd__<source>` |

Where `<source>` is the data origin (e.g., `apple_health`, `apple_watch`, `fitbit`).

### Usage

```python
from lamp_toolkit.features.health import heart_rate, mean_hr, resting_hr, hrv_rmssd
from lamp_toolkit.core import MS_IN_DAY

# Generic function with feature parameter
result = heart_rate(id='U123', start=start, end=end, feature='mean')

# Convenience functions
mean = mean_hr(id='U123', start=start, end=end)
resting = resting_hr(id='U123', start=start, end=end)
hrv = hrv_rmssd(id='U123', start=start, end=end)

# Daily aggregates
daily = heart_rate(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY,
    feature='resting'
)
```

### HRV Approximation

The `hrv_rmssd` feature approximates HRV by:

1. Converting HR (BPM) to R-R intervals: `RR = 60000 / HR`
2. Computing successive differences
3. Calculating RMSSD: `sqrt(mean(diffs²))`

> **Note:** This is an approximation. For accurate HRV, use raw R-R interval data from `lamp.heartratevariability_sdnn` if available.

---

## Step Count

Daily step count from HealthKit/Health Connect and native pedometer.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | `lamp.steps` (HealthKit), `lamp.pedometer` (native) |
| **Output** | `step_count__<source>` |
| **Export** | "Steps (Apple Health)" or "Steps (Phone)" |

```python
from lamp_toolkit.features.health import step_count
from lamp_toolkit.core import MS_IN_DAY

# Total steps in period
total = step_count(id='U123', start=start, end=end)

# Daily step counts
daily = step_count(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY
)
```

---

## Sleep Duration

Sleep duration from HealthKit/Health Connect.

| Property | Value |
|----------|-------|
| **Unit** | milliseconds |
| **Source** | `lamp.sleep` |
| **Output** | `sleep_duration__<source>` |
| **Export** | "Sleep Duration (Apple Health)" |

### Duration Types

| Type | Description |
|------|-------------|
| `in_bed` | Time in bed (includes awake periods) |
| `in_sleep` | Actual sleep time |
| `in_awake` | Awake time during sleep session |

```python
from lamp_toolkit.features.health import sleep_duration
from lamp_toolkit.core import MS_IN_DAY

# Total sleep
sleep = sleep_duration(id='U123', start=start, end=end, duration_type='in_sleep')

# Daily sleep
daily = sleep_duration(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY,
    duration_type='in_sleep'
)
```

---

## Battery Level

Device battery level from native device state.

| Property | Value |
|----------|-------|
| **Unit** | percent (0-100) |
| **Source** | native |
| **Output** | `battery_level__native` |
| **Export** | "Battery Level (%) (Phone)" |

```python
from lamp_toolkit.features.health import battery_level

# Mean battery level
mean_battery = battery_level(id='U123', start=start, end=end)
```

---

## Data Formats

### Heart Rate Data

```python
pd.DataFrame([
    {'timestamp': 1700000000000, 'value': 72, 'source': 'apple_watch'},
    {'timestamp': 1700000060000, 'value': 75, 'source': 'apple_watch'},
])
```

### Steps Data

```python
pd.DataFrame([
    {'timestamp': 1700000000000, 'value': 100, 'source': 'apple_health'},
    {'timestamp': 1700003600000, 'value': 500, 'source': 'apple_health'},
])
```

### Sleep Data

```python
pd.DataFrame([
    {
        'timestamp': 1700000000000,
        'representation': 'in_sleep',
        'duration': 25200000,  # 7 hours in ms
        'source': 'apple_health'
    },
])
```

---

## Research Citations

- Task Force of ESC/NASPE (1996). "Heart rate variability: standards of measurement." *Circulation*. DOI:10.1161/01.CIR.93.5.1043
- Shaffer & Ginsberg (2017). "An Overview of Heart Rate Variability Metrics." *Frontiers in Public Health*. DOI:10.3389/fpubh.2017.00258
