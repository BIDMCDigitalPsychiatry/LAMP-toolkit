# LAMP-Toolkit

**Feature extraction toolkit for LAMP Platform digital phenotyping data**

[![PyPI](https://img.shields.io/pypi/v/lamp-toolkit)](https://pypi.org/project/lamp-toolkit/)
[![Python](https://img.shields.io/pypi/pyversions/lamp-toolkit)](https://pypi.org/project/lamp-toolkit/)
[![License](https://img.shields.io/github/license/BIDMCDigitalPsychiatry/LAMP-toolkit)](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/blob/main/LICENSE)
[![Tests](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/actions/workflows/test.yml/badge.svg)](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/actions/workflows/test.yml)

LAMP-Toolkit provides a modern, flexible approach to extracting behavioral features from LAMP Platform sensor data. It's designed for researchers analyzing digital phenotyping data from smartphones and wearables.

## Key Features

- **Flexible Data Loading**: Work with LAMP API data or local files (CSV, JSON, Parquet)
- **Comprehensive Features**: Location, screen, communication, health, and activity features
- **Resolution Support**: Aggregate features over custom time windows (daily, weekly, etc.)
- **Type-Safe**: Full type hints and Pydantic validation
- **Well-Tested**: Extensive test suite with known expected values
- **Research-Ready**: Features grounded in published digital phenotyping research

## Quick Start

### Installation

```bash
pip install lamp-toolkit
```

### Basic Usage

```python
from lamp_toolkit.features.health import heart_rate
from lamp_toolkit.core import MS_IN_DAY

# With participant ID (fetches from LAMP API)
result = heart_rate(
    id='U1234567890',
    start=start_timestamp,
    end=end_timestamp,
    resolution=MS_IN_DAY,
    feature='mean'
)

# With pre-loaded data
import pandas as pd

hr_data = pd.DataFrame([
    {'timestamp': 1700000000000, 'value': 72},
    {'timestamp': 1700000060000, 'value': 75},
    {'timestamp': 1700000120000, 'value': 68},
])

result = heart_rate(data=hr_data, feature='resting')
# Returns: 68.2 (5th percentile estimate)
```

## Feature Categories

| Category | Features | Data Source |
|----------|----------|-------------|
| **Location** | Hometime, entropy, trips, significant locations | `lamp.gps` |
| **Screen** | Screen duration, unlocks, wakes | `lamp.device_state` |
| **Communication** | Call/text counts, duration, degree | `lamp.telephony`, `lamp.sms` |
| **Health** | Steps, sleep, heart rate, HRV | `lamp.steps`, `lamp.sleep`, `lamp.heart_rate` |
| **Motion** | Accelerometer jerk | `lamp.accelerometer` |
| **Device** | App time, data quality | `lamp.device_usage` |
| **Activities** | Survey responses, game performance | Activity events |

## Comparison with LAMP-cortex

LAMP-Toolkit is the recommended successor to LAMP-cortex:

| Feature | LAMP-cortex | LAMP-Toolkit |
|---------|-------------|--------------|
| Data Input | LAMP API only | LAMP API + local files |
| Type Safety | Limited | Full type hints |
| Testing | Minimal | Comprehensive with fixtures |
| Python | 3.7+ | 3.9+ |
| Maintenance | Legacy | Active development |

See the [Migration Guide](getting-started/migration.md) for details on transitioning from cortex.

## Links

- [GitHub Repository](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit)
- [LAMP Platform](https://www.digitalpsych.org/lamp)
- [Issue Tracker](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/issues)
