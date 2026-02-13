# Location Features

GPS-based mobility and location features from native phone sensors.

## Data Sources

| Sensor Origin | Description |
|---------------|-------------|
| `lamp.gps` | Native GPS coordinates |

**Output columns:** All location features use the `__native` suffix (e.g., `hometime__native`).

## Features

### hometime

Time spent at the most-visited location (presumed home).

| Property | Value |
|----------|-------|
| **Unit** | milliseconds |
| **Output** | `hometime__native` |
| **Export** | "Home Time (hrs)" |

```python
from lamp_toolkit.features.location import hometime
from lamp_toolkit.core import MS_IN_DAY

# Single aggregate
total = hometime(id='U123', start=start, end=end)

# Daily values
result = hometime(
    id='U123',
    start=start,
    end=end,
    resolution=MS_IN_DAY
)
```

### entropy

Shannon entropy of location distribution (mobility diversity).

| Property | Value |
|----------|-------|
| **Unit** | bits |
| **Output** | `entropy__native` |
| **Export** | "Location Entropy (Phone)" |

```python
from lamp_toolkit.features.location import entropy

result = entropy(id='U123', start=start, end=end)
```

### trips

Detect trips between locations.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Output** | `trips__native` |
| **Export** | "Trip Count (Phone)" |

```python
from lamp_toolkit.features.location import trips

# Returns count of detected trips
count = trips(id='U123', start=start, end=end)

# With resolution returns daily trip counts
daily = trips(id='U123', start=start, end=end, resolution=MS_IN_DAY)
```

### significant_locations

Cluster GPS points to identify significant places.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Output** | `significant_locations__native` |
| **Export** | "Significant Locations (Phone)" |

```python
from lamp_toolkit.features.location import significant_locations

locations = significant_locations(id='U123', start=start, end=end)
```

### trip_distance

Total distance traveled.

| Property | Value |
|----------|-------|
| **Unit** | kilometers |
| **Output** | `trip_distance__native` |
| **Export** | "Trip Distance (km) (Phone)" |

```python
from lamp_toolkit.features.location import trip_distance

distance = trip_distance(id='U123', start=start, end=end)
```

### trip_duration

Time spent traveling.

| Property | Value |
|----------|-------|
| **Unit** | milliseconds |
| **Output** | `trip_duration__native` |
| **Export** | "Trip Duration (Phone)" |

```python
from lamp_toolkit.features.location import trip_duration

duration = trip_duration(id='U123', start=start, end=end)
```

## Optional Dependencies

Location features require the `location` extras:

```bash
pip install lamp-toolkit[location]
```

This installs `scikit-learn` (for clustering) and `geopy` (for distance calculations).
