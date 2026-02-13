# Migration from LAMP-cortex

This guide helps you transition from LAMP-cortex to LAMP-Toolkit.

## Why Migrate?

| Aspect | LAMP-cortex | LAMP-Toolkit |
|--------|-------------|--------------|
| **Data Sources** | LAMP API only | LAMP API + CSV/JSON/Parquet |
| **Type Safety** | Limited | Full type hints + Pydantic |
| **Testing** | Minimal coverage | Comprehensive with fixtures |
| **Documentation** | Basic docstrings | Full API docs + examples |
| **Maintenance** | Legacy mode | Active development |
| **Python** | 3.7+ | 3.9+ (modern features) |

## Key Differences

### 1. Function Signatures

**cortex style:**
```python
# cortex uses **kwargs for everything
result = cortex.secondary.hometime.hometime(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY
)
```

**toolkit style:**
```python
# toolkit uses explicit parameters
from lamp_toolkit.features.location import hometime

result = hometime(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY
)
```

### 2. Data Input Flexibility

**cortex:** Only LAMP API
```python
# Must always provide participant ID
result = cortex.secondary.hometime.hometime(id='U123', start=s, end=e)
```

**toolkit:** LAMP API or DataFrame
```python
from lamp_toolkit.features.location import hometime

# Option 1: LAMP API
result = hometime(id='U123', start=s, end=e)

# Option 2: Local data
result = hometime(data=my_gps_dataframe)
```

### 3. Return Format

Both return similar formats for resolution mode, but toolkit is more consistent:

```python
# Both return this structure with resolution:
{
    'timestamp': start,
    'duration': end - start,
    'resolution': resolution,
    'data': [
        {'timestamp': window_start, 'value': computed_value},
        ...
    ]
}
```

## Feature Mapping

| cortex Feature | toolkit Feature |
|----------------|-----------------|
| `cortex.secondary.hometime` | `lamp_toolkit.features.location.hometime` |
| `cortex.secondary.entropy` | `lamp_toolkit.features.location.entropy` |
| `cortex.secondary.screen_duration` | `lamp_toolkit.features.screen.screen_duration` |
| `cortex.secondary.call_number` | `lamp_toolkit.features.communication.call_number` |
| `cortex.secondary.step_count` | `lamp_toolkit.features.health.step_count` |
| `cortex.secondary.healthkit_sleep_duration` | `lamp_toolkit.features.health.sleep_duration` |
| *N/A* | `lamp_toolkit.features.health.heart_rate` |

## Migration Example

### Before (cortex)

```python
import cortex
import LAMP

LAMP.connect()

# Run analysis
results = {}

results['hometime'] = cortex.secondary.hometime.hometime(
    id=participant_id,
    start=start,
    end=end,
    resolution=MS_IN_DAY
)

results['screen'] = cortex.secondary.screen_duration.screen_duration(
    id=participant_id,
    start=start,
    end=end,
    resolution=MS_IN_DAY
)
```

### After (toolkit)

```python
from lamp_toolkit.features.location import hometime
from lamp_toolkit.features.screen import screen_duration
from lamp_toolkit.core import MS_IN_DAY
import LAMP

LAMP.connect()

# Run analysis
results = {}

results['hometime'] = hometime(
    id=participant_id,
    start=start,
    end=end,
    resolution=MS_IN_DAY
)

results['screen'] = screen_duration(
    id=participant_id,
    start=start,
    end=end,
    resolution=MS_IN_DAY
)
```

## New Features in Toolkit

Features available in toolkit but not in cortex:

### Heart Rate Aggregates

```python
from lamp_toolkit.features.health import heart_rate

# Mean, min, max, std, median, resting, HRV
result = heart_rate(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY,
    feature='resting'  # 5th percentile
)
```

### Feature Registry

```python
from lamp_toolkit.features import list_features, get_feature

# Discover all features
for feature in list_features():
    print(f"{feature.name}: {feature.description}")

# Get feature metadata
hr_meta = get_feature('heart_rate')
print(hr_meta.research_citations)
```

## Getting Help

- [GitHub Issues](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/issues)
- [Documentation](https://bidmcdigitalpsychiatry.github.io/LAMP-toolkit)
