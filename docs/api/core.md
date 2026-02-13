# Core API Reference

## Time Constants

```python
from lamp_toolkit.core import (
    MS_IN_SECOND,  # 1000
    MS_IN_MINUTE,  # 60000
    MS_IN_HOUR,    # 3600000
    MS_IN_DAY,     # 86400000
)
```

## Data Fetchers

::: lamp_toolkit.core.data_fetchers
    options:
      show_root_heading: false
      members:
        - fetch_gps
        - fetch_device_state
        - fetch_telephony
        - fetch_steps
        - fetch_accelerometer
        - fetch_sleep
        - fetch_heart_rate
